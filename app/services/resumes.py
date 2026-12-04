"""Read and extract resume evidence locally."""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from app.services.career import SKILLS, detected_skills

MAX_FILE = 5 * 1024 * 1024
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SECTION = re.compile(r"^(education|technical skills|skills|projects?|internships?|(?:work )?experience|certifications?|achievements?|awards|links|portfolio)\s*:?\s*$", re.I)


def document_text(filename, data, parser="local"):
    suffix = Path(filename).suffix.lower()
    if suffix == ".docx":
        try:
            with zipfile.ZipFile(BytesIO(data)) as archive:
                members = archive.infolist()
                if len(members) > 300 or sum(x.file_size for x in members) > 15 * 1024 * 1024:
                    raise ValueError("This DOCX has too much decompressed content.")
                if any(x.flag_bits & 1 for x in members):
                    raise ValueError("Remove password protection and try again.")
                root = ET.fromstring(archive.read("word/document.xml"))
                text = "\n".join("".join(t.text or "" for t in p.iter(WORD + "t")) for p in root.iter(WORD + "p"))
        except (zipfile.BadZipFile, KeyError, ET.ParseError, OSError) as exc:
            if data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
                raise ValueError("The DOCX may be password-protected. Save an unlocked copy.") from exc
            raise ValueError("This DOCX could not be read.") from exc
        return docling_text(suffix, data) if parser == "docling" else text
    if suffix != ".pdf" or not data.startswith(b"%PDF-"):
        raise ValueError("This PDF could not be read.")
    with TemporaryDirectory(prefix="nexora-resume-") as directory:
        path = Path(directory) / "resume.pdf"
        path.write_bytes(data)
        try:
            info = subprocess.run(["pdfinfo", str(path)], capture_output=True, timeout=8, check=False)
            if b"Incorrect password" in info.stderr or re.search(rb"Encrypted:\s+yes", info.stdout):
                raise ValueError("Remove PDF password protection and try again.")
            if info.returncode or not re.search(rb"Pages:\s+\d+", info.stdout):
                raise ValueError("This PDF could not be read.")
            if parser == "docling":
                return docling_text(suffix, data)
            result = subprocess.run(["pdftotext", "-f", "1", "-l", "20", "-layout", str(path), "-"], capture_output=True, timeout=10, check=False)
            if result.returncode:
                raise ValueError("This PDF could not be read.")
            return result.stdout[:80000].decode(errors="replace")
        except FileNotFoundError as exc:
            raise ValueError("Local PDF parsing is unavailable. Upload DOCX or use the manual profile.") from exc
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Local PDF parsing timed out. Try a shorter document.") from exc


def docling_text(suffix, data):
    with TemporaryDirectory(prefix="nexora-docling-") as directory:
        path = Path(directory) / ("resume" + suffix)
        path.write_bytes(data)
        try:
            result = subprocess.run([sys.executable, "-m", "app.services.docling_worker", str(path)],
                                    capture_output=True, timeout=45, check=False)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Docling timed out. Try the local parser or edit the profile manually.") from exc
        if result.returncode:
            raise ValueError("Docling or its local models are unavailable. Use the local parser or enter your profile manually.")
        return result.stdout[:80000].decode(errors="replace")


def extract(filename, data, parser):
    text = document_text(filename, data, parser).strip()[:30000]
    if len(re.sub(r"\s", "", text)) < 8:
        raise ValueError("No readable text found. Upload a text-based resume or fill in your profile.")
    lines = [re.sub(r"\s+", " ", line).strip().lstrip("• ") for line in text.splitlines() if line.strip()]
    name = lines[0] if re.fullmatch(r"[^\W\d_][\w .’'-]{2,70}", lines[0]) and len(lines[0].split()) in range(2, 6) and not SECTION.fullmatch(lines[0]) else ""
    sections = {}
    section = ""
    for line in lines[:500]:
        if SECTION.fullmatch(line):
            section = line.rstrip(":").lower()
            sections.setdefault(section, [])
        elif section:
            sections[section].append(line[:360])
    edu = sections.get("education", [])[:5]
    year = next((int(y) for line in edu for y in re.findall(r"\b20[1-5]\d\b", line)[-1:]), None)
    degree = next((m.group(0) for line in edu if (m := re.search(r"\b(?:B\.?Tech|B\.?Sc|B\.?E|M\.?Tech|M\.?Sc|B\.?C\.?A|M\.?C\.?A|B\.?Com|M\.?Com|PhD|Bachelor(?: of [A-Za-z ]{3,40})?)\b", line, re.I))), "")
    fragments = [value.strip(" ,–—-") for line in edu for value in re.split(r"[·|]", line)]
    university = next((part for part in fragments if len(part) <= 140 and re.search(r"\b(university|institute|college|polytechnic)\b", part, re.I)), "")
    branch = next((m.group(0) for line in edu if (m := re.search(r"\b(?:computer science|CSE|information technology|electrical engineering|mechanical engineering|mathematics|economics|statistics)\b", line, re.I))), "")
    links = [u.rstrip(".,)") for u in re.findall(r"https?://[^\s<>\"]{4,300}", text)[:16]]
    projects = (sections.get("projects") or sections.get("project") or [])[:12]
    experience = [x for key, values in sections.items() if "experience" in key or "internship" in key for x in values][:16]
    evidence = {}
    for skill in SKILLS:
        evidence[skill] = next((line for line in projects + experience if skill in detected_skills(line)), "")
    return dict(name=name, degree=degree, university=university, branch=branch, graduation_year=year, education=edu, projects=projects, experience=experience,
        skills=[dict(name=skill, evidence=evidence[skill]) for skill in detected_skills(text)],
        certifications=(sections.get("certifications") or sections.get("certification") or [])[:12],
        achievements=(sections.get("achievements") or sections.get("awards") or [])[:12], links=links)


def extract_certificate(filename, data, parser):
    text = document_text(filename, data, parser)
    candidates = [line.strip() for line in text.splitlines() if 5 <= len(line.strip()) <= 160]
    if not candidates:
        raise ValueError("No readable text found. Upload a text-based certificate.")
    return {"certificate_lines": candidates[:20]}


def example_docx(name):
    from xml.sax.saxutils import escape

    texts = [name, "Education", "B.Tech Computer Science · Aurora Institute · Expected 2027", "Skills",
             "Python, Git, SQL, Data structures", "Projects", "Campus Route Planner — used Python and Git to build and test routing.",
             "Experience", "Software Lab Intern — wrote SQL reports for sample data.", "Certifications",
             "Foundations of Data Literacy", "Achievements", "Finalist, Aurora Student Build Week",
             "Links", "https://example.invalid/arjun-projects"]
    file = BytesIO()
    with zipfile.ZipFile(file, "w") as archive:
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        archive.writestr("_rels/.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        contents = "".join(f"<w:p><w:r><w:t>{escape(x)}</w:t></w:r></w:p>" for x in texts)
        archive.writestr("word/document.xml", f'<w:document xmlns:w="{WORD[1:-1]}"><w:body>{contents}</w:body></w:document>')
    return file.getvalue()
