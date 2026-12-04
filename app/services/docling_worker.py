"""Optional local Docling converter subprocess."""
import sys

from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter

if __name__ == "__main__":
    converter = DocumentConverter(allowed_formats=[InputFormat.DOCX, InputFormat.PDF])
    print(converter.convert(sys.argv[1], max_num_pages=20, max_file_size=5 * 1024 * 1024).document.export_to_markdown())
