# NEXORA CareerBridge

## Hackathon quick guide

### What to say in 30 seconds

“Nexora helps college students find real jobs and prepare for a specific role. Students review a profile made from their resume, find jobs in plain English, and see which employer requirements they meet or still need to check. Once they pick a job, Nexora gives them a study plan and lets them practise an interview. They apply on the company website and track it here.”

Asha can go from an employer’s requirement to a task she can do today. If a listing asks for SQL and she has confirmed SQL without an example, **Get ready for this job** shows one practice activity alongside the profile evidence. The saved plan still points to that listing. She can complete a task, reload, and see her progress. This is the shortest demonstration of what Nexora adds to a chat interface.

### Live demo in five minutes

Use a test student and a sample resume. Asha studies BTech Computer Science, graduates in 2028 and knows Python and SQL.

| Step | Click or type | What to show the judges |
|---|---|---|
| 1 | Sign in or finish setup with a sample resume. | Show the reviewed profile. Students choose what to save. |
| 2 | Type **Find jobs** in Chat. | Point to **checked → matched**, the filters, and the number shown on the first page. |
| 3 | Type **I meant jobs, no internships**. Then try **Find software engineering jobs in Bengaluru**. | Show the change in filters. If a strict full-time filter removes jobs with a blank type, type **Any job type**. |
| 4 | Click **View details** on a relevant job. Open **Can I apply?** | Show the employer source, a stated requirement, and one field the student still needs to check. |
| 5 | Choose **Make a study plan** directly below the match. Set 20 days and 25 minutes. In chat, **Make a 20-day study plan for this job, 25 minutes a day** also works. | Open the saved plan, complete a task, reload, and show that progress stayed. |
| 6 | Return to the job, choose **Start mock interview**, and answer one question. | Show feedback. If time is short, leave the interview for Q&A. |
| 7 | Choose **Save job → Saved**. | Show the original employer link, the application tracker, and where to set a reminder. |

For a demo that works during a provider outage, use **Find jobs → View details → Make a study plan**. This path uses the same job and profile and works without AI. The labelled **Showcase** is also available.

### What students can try

These are example prompts. Counts, recommendations and availability depend on the selected job, saved profile and current sources.

| Where | Try this | What opens or changes |
|---|---|---|
| First sign-in | **Connect AI → Upload resume → Confirm resume details** | Opens chat with the reviewed profile. PDF and DOCX are supported. |
| First sign-in | **Continue without AI → Enter details myself** | Opens the student workspace with the details you saved. |
| Chat attachment | **+ → Upload resume** or **Upload certificate** | Opens a document review in chat. Check and edit the details before saving. |
| Chat | “I like maths and programming. What careers fit?” | Explains options such as software, data or quantitative development, with a starting point. |
| Chat | “Find jobs.” | Checks the catalogue. The results panel shows the total and loads 12 at a time. |
| Chat | “Find full-time software engineering jobs worldwide.” | Applies the requested role, job type and region. |
| Chat | “Only Bengaluru.” | Changes the current search location. |
| Chat | “I meant jobs, no internships.” | Excludes recognised internships and drops the old internship eligibility filters. Jobs with no published type keep that label. |
| Chat | “Clear filters.” | Starts a broad search. **Any job type** removes the job-type restriction. |
| Find jobs | Search a company or title, then choose **Next page**. | Browses all matching pages without an AI key. |
| Results | Choose **View details**, or type “Show me job 2.” | Opens the listing or selects that result for chat. |
| Chat | “Compare jobs 1 and 2.” | Compares the available requirements, location and other job facts. |
| Job details | “Can I apply?” | Explains stated requirements and which ones still need checking. |
| Job details | “What skills should I learn for this job?” | Shows skill gaps and ways to practise. |
| Chat | “What project should I build for this job?” | Suggests a project based on the listing and your skills. |
| Chat | “Improve my resume for this job.” | Suggests edits using the saved profile and the job. |
| Chat | “Make a 20-day study plan for this job, 25 minutes a day.” | Saves a plan and gives you a link to its tasks, resources and notes. |
| Prepare | **My study plan → New study plan** or **Adjust schedule** | Creates another plan or edits the current one. Choose **Use the selected job** when starting from a listing. |
| Chat | “Check my SQL.” | Starts a short question with a known answer. Passing can add evidence and update related unfinished study tasks. |
| Chat | “Start a mock interview for this job.” | Starts a practice interview one question at a time. Type **stop interview** to end it. |
| Chat | “Find interview experiences for Jane Street Quantitative Trader.” | Shows official material where available, reports where authorised and found, and labelled practice. |
| Job details | **Save job → Saved** | Opens your tracker with dates, notes and stage changes. |
| Chat | “I applied today.” | Asks you to confirm the tracker update for the selected job. |
| Chat | “Remind me to follow up on 15 December 2026.” | Saves a future date for the current job. Choose a future date on demo day. Due reminders appear in the bell. |
| Chat | **New chat → History** | Starts a separate conversation or returns to an earlier one. Close and reopen Jobs without losing the current results. |

### What to show when a judge challenges a claim

| Judge concern | Show this on screen | What we can establish |
|---|---|---|
| This is a general chatbot | Open a real job, check its requirements, make a plan and reload it. | The job, profile checks, tasks and completion stay connected independently of the provider. |
| The AI might invent jobs | Open the employer feed and the listing's original URL. Open **What I checked**. | Job cards and links come from stored publisher data. |
| A high score could mislead students | Show the number of required and preferred skills behind the score and an eligibility field that needs verification. | The score covers parsed skills. The company decides hiring and eligibility. |
| A student can claim any skill | Show the resume label, a student example and a short scored question. | Each label has a limited meaning. One answer can change a practice suggestion. |
| Student information is sensitive | Show where a student confirms a draft, exports their data or removes their AI connection. | Resume files and student records are owner-scoped in Nexora. Connected AI receives the context needed for the selected task. |
| The connection might fail on stage | Create a plan from a job page, open a local assessment, then use the labelled showcase if a predictable listing helps. | The core job-to-plan flow runs in Python and can use stored data during an outage. |

### Main files to show judges

Start with the first three. Open the others when the judge asks about that feature.

| File | What to point to |
|---|---|
| [chat.tsx](../frontend/src/components/chat.tsx) | The chat screen displays checked and matched counts, job details, and links to saved plans. |
| [chat_routes.py](../app/chat_routes.py) | The API chooses a supported action, calls it, and sends progress and results back to the browser. |
| [services/chat.py](../app/services/chat.py) | The search checks which filters the student asked for, examines the catalogue, and ranks the matches. |
| [sources.py](../app/services/sources.py) | Imports public job feeds, retains source IDs and URLs, and flags listings that disappear. |
| [career.py](../app/services/career.py) | Compares the profile with employer requirements and turns skill gaps into study tasks. |
| [main.py](../app/main.py) | Saves study plans and tasks. Also serves job details, resumes and the tracker. |
| [deepseek.py](../app/services/deepseek.py) | Connects to the AI provider and keeps the API key on the server. |
| [models.py](../app/db/models.py) | Defines the student, profile, chat, job, plan and application records. |
| [preparation.tsx](../frontend/src/pages/preparation.tsx) | Opens the job-linked plan, sets study time, records progress and links back to the job. |
| [practice.py](../app/services/practice.py) | Holds short answer-key checks and the AI mock interview turn logic. |
| [resumes.py](../app/services/resumes.py) | Reads document text and prepares an editable profile draft. |
| [test_chat.py](../tests/test_chat.py) and [browser.mjs](../frontend/tests/browser.mjs) | Exercise search corrections, the private chat, and the student workflow in Chromium. |

**Fast judge answers**

- **Why use AI?** Students can describe what they need in their own words. AI also helps read resumes and provide mock interview feedback.
- **How do you know what was searched?** The backend records the number checked, the number matched, and the filters. On 5 December 2026, the broad prompt checked 2,812 and the correction returned 2,638 after excluding recognised internships.
- **Why can a narrow search give zero?** Some employers leave out job type or eligibility. The test found zero India software listings explicitly labelled full-time. **Any job type** turned up 15 when that single filter was cleared.
- **What if the API fails?** Browse the catalogue and create a study plan directly from a job. Basic broad search and explicit plan prompts also work in chat without an AI key. AI resume review and mock feedback require a provider.
- **What is the biggest limitation?** Coverage comes from supported public job feeds. Some listings leave out pay, job type, eligibility or deadlines. Students still use the employer’s website to apply.

[System diagram](#c-how-the-application-works) · [48 judge questions](#l-questions-judges-may-ask) · [Test results](TEST_PLAN.md) · [Hackathon slides](NEXORA_HACKATHON.pptx)

## A. What is NEXORA?

Nexora addresses the **TECHSIEGE Career and Placement Readiness Coach** challenge. A student often has a resume, coursework and some projects, but cannot tell which jobs fit or what to learn next. General advice rarely explains which employer requirement led to a recommendation.

Nexora reads a confirmed profile, searches public employer listings and turns gaps into a study plan. Each recommendation can be checked against a listing, the student’s saved information or a clearly labelled practice exercise. The product focuses on personalisation, practical preparation, responsible guidance and explainable recommendations.

## B. What students can do

| Student action | What Nexora does | What the student receives |
|---|---|---|
| Sign in and choose **Upload resume** or **Enter details myself** | Guides setup before chat. Saves details such as BTech, CSE, 2027 and Python only after review | A reusable student profile |
| Select **New chat**, or open **History** | Saves independent conversations with their own results, selected job and follow-ups | A fresh chat or the earlier conversation. History also lets you delete the open chat |
| Use **+ → Upload resume** in chat and review a PDF or DOCX | Reads local text and extracts likely fields. A connected provider reads the text during setup. **Read with AI** is available in chat | Editable education, skills, projects, work history, certificates, achievements and links |
| “I like maths and programming. What careers fit?” | Uses profile interests and skills to rank relevant career directions, then explains them | Options such as software engineering, backend, quant development, quant research, data, AI, cybersecurity, cloud, fintech and research |
| “Find C++ internships in Bengaluru” | Interprets the role, skills and region and filters public listings | Jobs on the right, with source, requirements, pay and deadline when published |
| “Only show internships in the US” | Refines the saved search | A new results list while the existing chat stays open |
| “Can I apply for job 2?” | Compares explicit job rules with confirmed profile fields | Which requirements match, which conflict and which need checking |
| “What skills am I missing?” | Compares required and preferred skills | Skill gaps, profile evidence and suggested practice |
| “Prepare me for this internship in 30 days” | Combines the job, skill gaps, time, and practice preference | A saved, editable weekly plan with learning links, project work, interview practice and a skill check |
| “Check my Python” | Uses a stored question and answer key | Immediate feedback and an update to relevant unfinished study tasks |
| “Improve my resume for this job” | Compares available resume and profile information with the actual job | Suggestions about what to highlight and what details to add |
| “What project should I build?” | Uses the job requirements and gaps | A practical project suggestion with a reason |
| “Find public interview experiences for Jane Street Quantitative Developer” | Uses authorised Reddit access when configured and shows applicable official links | Candidate reports where available, official Jane Street material, and labelled practice questions |
| “Start a Python mock interview” | Asks one question at a time and reviews each answer | Up to three rounds, explanations and saved practice history |
| “Save this job” | Adds it to the student’s tracker | A saved item and link to **My applications** |
| “I applied to this job today” | Shows a proposed application update before writing it | A confirmation card and application date in the tracker after approval |
| “Remind me about the interview on 11 December 2026” | Saves the date for the selected job if it is current or future | A private in-app reminder when due |
| “Check my public project links” | Looks up linked public GitHub repositories | Repository name, language if published, and a source link. Authorship remains unverified. |

You can attach and review documents, browse jobs, run local exercises and open saved student tools before enabling the chatbot. Use **Find jobs**, **Saved** and **Prepare** in the top navigation. Open the account menu for profile, career and settings screens. The [interactive showcase](http://127.0.0.1:5173/showcase) uses labelled synthetic data.

## C. How the application works

```mermaid
flowchart LR
    Student["Student"] --> UI["React / Vite"]
    UI -->|"Session cookie with API requests"| API["FastAPI · Pydantic · ownership checks"]
    API -->|"NDJSON events"| UI
    API --> Chat["Chat router · validated action"]
    Chat -->|"Bounded text and facts"| AI["DeepSeek / AgentRouter"]
    AI -->|"Action JSON or wording"| Chat
    API --> Files["PDF / DOCX reader"]
    Chat --> Files
    API --> Search["Search and manual refresh"]
    Chat --> Search
    Boards["Configured employer APIs"] --> Search
    Search --> Match["Python eligibility and skill evidence"]
    API --> Match
    Match --> Plan["Study plan and local skill checks"]
    Chat --> Plan
    Chat --> Interview["Mock interview and public interview sources"]
    Chat --> Tracker["Saved jobs and application tracker"]
    API --> Tracker
    Tracker --> Reminders["In-app reminder view"]
    Search --> DB[("SQLite via SQLAlchemy")]
    API --> DB
    Files --> DB
    Match --> DB
    Plan --> DB
    Interview --> DB
    Tracker --> DB
    Chat --> Keys["Encrypted provider key files"]
```

React serves the workspace. Its API wrapper sends the session cookie and reads normal JSON or chat events, depending on the endpoint. Vite proxies `/api` to FastAPI during local development. On a laptop, chat and results scroll independently. **Close jobs** restores a wide chat. On a phone, **Chat** and **Jobs** switch the visible panel.

## D. Complete data flow

| Student action | Main API and implementation | What changes |
|---|---|---|
| Register and sign in | `POST /api/auth/register` or `/api/auth/login` in `main.py` | The server hashes the password with scrypt, creates a profile on registration, and sets an HttpOnly session cookie. SQLite stores the token digest and expiry. |
| Upload a document | `POST /api/resumes` in `main.py`, `resumes.py` | File size, extension and readable format are checked. An account-scoped hash reuses an identical upload. Poppler or DOCX XML provides text for an editable local draft. |
| Review or confirm | `POST /api/resumes/{id}/ai-draft` in `chat_routes.py`, then `/api/resumes/{id}/confirm` in `main.py` | If selected, the configured provider returns a typed draft from document text. The student can edit it. Confirming updates the profile, marks the resume confirmed, and records an audit event. Before confirmation, existing profile fields remain available. |
| Ask to find jobs | `POST /api/chat` in `chat_routes.py` and `services/chat.py` | The message is routed to an allowed action. Simple prompts are recognised in Python. For other prompts, the model receives relevant profile details, bounded history, active filters and selected job context. |
| Contact job sources | `sources.refresh` from chat or `POST /api/sources/refresh` | The server checks stale feeds with bounded parallel requests. Source+ID and normalised URLs identify repeats. On a failed fetch the previous catalogue remains available. A successful snapshot can mark absent postings removed. |
| Filter and open jobs | `chat.catalogue`, `GET /api/chat/jobs`, `GET /api/jobs` | Search checks the available catalogue before choosing the first page. The thread stores ordered job IDs and the filters. Each page includes source details and fit computed for that student's profile. |
| Check my match | `POST /api/jobs/{id}/match` and `career.assess` | The server checks listed rules and separately weights the parsed skills. The full job page saves a match snapshot. Both job views derive practice priorities from the same evidence. |
| Create or adjust a plan | `POST /api/roadmaps`, `PUT /api/roadmaps/{id}`, or a plan action in chat | A selected listing ID, role, duration and daily minutes are saved with weekly tasks. Matching task keys preserve progress, notes and skill-check tips. Completed or annotated tasks are retained even if the new plan changes focus. |
| Practise a skill | `POST /api/chat` with a prompt such as **Check my SQL** | Python asks a curated question and checks the answer. A correct reply adds that limited evidence to the profile. Matching unfinished tasks receive a follow-up tip. |
| Save or track a job | `PUT /api/applications/{job_id}`, or a confirmed chat proposal | One account-owned row per job records dates, notes, links and stage changes. The company’s application page opens separately. |
| Set or read a reminder | Tracker update, `GET /api/notifications`, `PUT /api/notifications/{id}/read` | An assessment, interview, application deadline or follow-up date can produce a due reminder in IST. The acknowledgment persists for the current reminder. |

### Follow one request through the code

```mermaid
sequenceDiagram
    actor S as Student
    participant UI as Chat screen
    participant API as FastAPI chat route
    participant AI as Configured AI
    participant Job as Search and matching
    participant DB as SQLite

    S->>UI: Find Python internships in Bengaluru
    UI->>API: POST /api/chat with session and thread
    API->>DB: Load owned thread and confirmed profile
    API->>AI: Ask for structured search intent
    AI-->>API: Proposed role, skills, location and type
    API->>Job: Validate filters against the request
    Job->>DB: Read catalogue after any stale feed refresh
    Job-->>API: Ordered IDs, checked count and match facts
    API->>DB: Save results with thread revision check
    API-->>UI: Progress, result count and first page
    S->>UI: Open a job, check fit, make a study plan
    UI->>API: POST /api/roadmaps with listing ID and time
    API->>Job: Turn parsed skill gaps into study tasks
    API->>DB: Save the plan and tasks
    API-->>UI: Job-linked plan with editable progress
```

Each chat stream sends actual work labels followed by reply text and a final event. The final chat write checks the thread revision, so an older response cannot overwrite a more recent one. If the request fails, the UI keeps the previous conversation and restores the draft. The Claude Code provider returns its text as one completed chunk. The HTTP streaming routes deliver fragments as the provider sends them.

## E. Technology used

| Technology | Why it is here |
|---|---|
| React and TypeScript | Interactive forms and panels with compile-time checks |
| Vite | Local web server and production build |
| Tailwind CSS, Base UI and adapted shadcn components | Consistent styling and accessible interaction primitives |
| Geist, Lucide and Motion | Readable type, familiar icons and restrained feedback |
| FastAPI and Pydantic | Typed HTTP routes and validation of both user and model output |
| SQLAlchemy, Alembic and SQLite | Persistent records, additive schema upgrades and easy local operation |
| PyCasbin and scrypt | Ownership checks and password hashing |
| HTTPX | Bounded network calls to model and job providers |
| Cryptography and Fernet | Encrypt model keys on the server |
| Poppler, Python XML and optional Docling | Read PDF and DOCX text before extracting fields |
| DeepSeek V4 Flash | Understand chat, help personalise guidance, review resumes and run mock interviews |
| AgentRouter and Claude Agent SDK | Connect through the account’s allowed mode. Options are Claude Code (Roamies), Anthropic Messages and OpenAI compatible. The SDK helper sends text with tools disabled. |
| Reddit Data API and GitHub API | Optional public candidate reports and public repository lookup |
| pytest and Chromium with Playwright | Backend and browser regression tests |

## F. Database

| Records | What they store and how they relate |
|---|---|
| `users`, `sessions`, `profiles` | One profile per student. Sessions reference a student and expire. Confirmed profile and skill evidence are stored as structured data. |
| `resumes` | Owned files, versions, extraction drafts and confirmation state. |
| `sources`, `opportunities` | One source has many listings. Each listing stores the employer’s external ID and URLs, metadata, feed timing and independent link-check result. |
| `assessments` | A saved student–job match. Short chat skill checks are recorded in the audit log and profile. |
| `roadmaps`, `tasks` | A study plan belongs to a student and stores an optional listing ID. Tasks store a stable key, week, instructions, an optional resource, practice time, notes and completion. |
| `applications`, `application_events` | A private tracker record per student and job. Events capture stage changes. Dates and links are on the tracker record. |
| `interviews` | Private questions, answers and feedback. |
| `chat_threads` | Independent chats with an owner, title, transcript, selected job, filters, result IDs and pending changes. Migration 0006 copied the existing chat state into this table. |
| `audit` | Selected profile, match, plan, assessment and application events. |
| `alembic_version` | Current database schema revision. |

```mermaid
erDiagram
    users ||--|| profiles : owns
    users ||--o{ sessions : signs_in
    users ||--o{ resumes : uploads
    users ||--o{ chat_threads : owns
    users ||--o{ assessments : compares
    users ||--o{ roadmaps : owns
    users ||--o{ interviews : practises
    users ||--o{ audit : records
    users ||--o{ applications : tracks
    sources ||--o{ opportunities : publishes
    opportunities ||--o{ assessments : evaluated_in
    opportunities ||--o{ applications : tracked_in
    opportunities o|..o{ roadmaps : links_to_by_id
    roadmaps ||--o{ tasks : contains
    applications ||--o{ application_events : records
```

The line from opportunities to roadmaps represents an optional application-level link. Other relationships shown are database foreign keys. The student ID comes from the authenticated session. Collection routes filter by that ID. Record routes check ownership through PyCasbin or the owned parent. Demo users have separate writable copies of synthetic activity. Public employer listing rows are shared across student workspaces.

Provider keys are encrypted separately from the database in a private directory. Store the encryption key and encrypted files together only in a protected backup. The database can contain private resumes and chat text.

## G. AI and application tools

The model helps with natural English, career guidance, explanation, resume extraction and interview interaction. The model proposes a structured action. Pydantic rejects invalid actions and Python runs only operations implemented by Nexora. The router only invokes listed application actions. The Claude Code helper sets empty tool and MCP lists and uses a temporary working directory.

Python owns dates, permission checks, matching weights, filters, URL rules, progress state and writes. Appending a proposed stage change does not submit an application. An explicit confirmation tied to the current proposal is required to update the tracker.

Nexora sends bounded recent context and relevant profile fields. Account passwords and the registered email are excluded from the ordinary chat profile payload. Student-entered text and uploaded resumes can still contain contact details. When AI is connected, setup explains that it sends uploaded resume text to the provider for review. In chat, students choose **Read with AI** for that step. Resume coaching can also use confirmed profile fields if the student opts in. **What I checked** contains actual sources and checks. It does not display private model reasoning.

If a provider is unavailable, the app preserves prior chat, shows the failure and allows retry or reconnection. Catalogue counts and search summaries come from Python. The app can show them as soon as the search finishes. Local student tools remain usable. Resetting or changing a provider does not delete the conversation.

Current connection documentation [DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/) · [AgentRouter](https://agentrouter.org/docs/pi.html)

## H. Job data

- **Greenhouse** — Cloudflare, Figma, Groww, Rubrik, Tower Research Capital, Jane Street and Stripe.
- **Lever** — Spotify, Zoox and Palantir.
- **Ashby** — Notion. Board availability can vary by network and over time.

These defaults are configurable in `.env`. Only publicly published boards are used. All 11 boards returned results in the live integration run. An earlier refresh on 5 December 2026 IST pulled 2,811 public job records. The later local read-only check found 2,812 public rows marked active and 15 marked removed. Those stored states change on refresh. See the test log for the subsequent live board fetch. A separate read-only check of the original 673 imports matched 536 of 538 Cloudflare IDs and URLs, and all 135 Figma IDs and URLs. Two original Cloudflare IDs were absent from the feed. Jobs may later be added or removed by their publishers.

The app stores the job URL and the separately supplied application URL. It keeps the source and external ID, normalises tracking parameters for duplicate detection, and hides jobs absent from a successful feed refresh. A passed employer deadline can also close a listing. A blocked page, timeout or failed board fetch preserves the record. A feed timestamp and an application-page check are shown separately. The link checker is limited to known public job hosts.

A broad chat search checks the available catalogue across configured boards. Chat shows 12 results per page and Find jobs shows 30. The checked count shows the number examined. The matched count shows the records that survived the filters. Country selection uses source country fields and recognised place names. Coverage is limited to configured boards. International remote eligibility needs its own check. Missing deadlines, pay, eligibility and location data stay unknown.

**Original imports** — The historical [implementation audit](NEXORA_IMPLEMENTATION_AUDIT.md) recorded 673 exact publisher URL matches, 431 confirmed application pages and 242 unverified pages at its earlier check. The new checks on 5 December 2026 IST used the original 673 records. Nexora recorded the second application-page check in the live database. The first read-only run confirmed 184 pages. The recorded run confirmed 179.

| Publisher | Original records | Exact ID and URL match in feed | Application page confirmed | Page check blocked (403) | No HTTP response | Separate application URL | Deadline | Duplicate URLs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cloudflare | 538 | 536 | 179 | 354 | 5 | 0 | 0 | 0 |
| Figma | 135 | 135 | 0 | 135 | 0 | 0 | 0 | 0 |
| **Total** | **673** | **671** | **179** | **489** | **5** | **0** | **0** | **0** |

For these imports Nexora uses the original employer URL when no separate application URL was published. Two original Cloudflare listings were absent from the current feed, and all original records remain stored. A 403 leaves the page status unknown.

Public contracts [Greenhouse](https://developers.greenhouse.io/job-board.html) · [Lever](https://github.com/lever/postings-api) · [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api)

## I. Algorithms with examples

- **Eligibility.** Compare explicitly stated graduation year, degree, branch and experience. A 2027 student meets a requirement that explicitly accepts 2027. If graduation year is absent from the profile, Nexora says it needs checking. Free-text work authorisation or location restrictions remain for the student to verify.
- **Skill match.** A required skill has weight two and a preferred skill has weight one. A student-supplied example or passed short assessment receives the full weight, a student-reported skill receives half, and a skill missing from the profile receives zero. The score is the supported share of listed weights. Suppose a job requires Python and Git. A Python project example and no Git entry give 2 out of 4, or 50%. The result measures coverage of parsed skills.
- **Skill gaps.** A missing Git entry means the profile has no Git evidence. A stated Git skill with no example can be improved by linking a real project. A correct short assessment demonstrates that question only. Advanced mastery requires broader evidence.
- **Career ranking.** Shared interest tags receive three points and listed profile skills one point each. Maths, programming and Python can rank quantitative development above options with fewer overlaps. The AI explains what each role involves.
- **Plan generation.** For a 30-day request, Nexora stores 30 days and groups the tasks into five weeks. Required gaps come first. A SQL gap may lead to a practice query, a project using a database, and a short SQL check. Passing a supported question adds limited evidence. Feedback updates matching unfinished tasks and survives a schedule edit. For a job with no parsed skills, the plan labels its career suggestions as general practice. A topic without a curated resource is shown without a link.
- **Filters.** “Internships in Bengaluru with C++” combines type, location and skill. A ₹20,000 monthly minimum keeps only explicitly comparable INR ranges. When enough information is absent, the assistant asks one relevant question or explains why no stored job matched.

## J. Run and restart on Ubuntu

Install Python 3.11 or newer, Node.js 22.12 or newer, npm and Poppler. Example Ubuntu packages after installing a supported Node version:

```bash
sudo apt install python3 python3-venv poppler-utils
cd ~/Downloads/Nexora
./start
```

Open [Nexora](http://127.0.0.1:5173). The first start installs missing dependencies, upgrades the local database and seeds the synthetic showcase. Run `curl -fsS http://127.0.0.1:8087/api/health` to check the API. Press **Ctrl+C** in the terminal that started Nexora to stop it, then run `./start` to restart. The same terminal shows backend and frontend logs. The instance left running after this update writes to `var/nexora-local.log`. To stop it, run `ps -p "$(cat var/nexora-local.pid)" -o pid,command`. Once that shows the Nexora start process, run `kill -TERM "$(cat var/nexora-local.pid)"`.

To inspect a port conflict, run `ss -ltnp | rg ':5173|:8087'`. Stop your older Nexora session or use different ports:

```bash
NEXORA_UI_PORT=5175 NEXORA_API_PORT=8089 NEXORA_PUBLIC_ORIGIN=http://localhost:5175 ./start
```

Open `http://127.0.0.1:5175` with that command. In an HTTPS deployment set the exact origin and use secure cookies.

**Connect the AI.** Sign in. Choose **DeepSeek** for a direct key or **AgentRouter** for an AgentRouter key. Use **Claude Code (Roamies)** with the model listed in your account when your key is configured for that route. Paste it into the app and select **Connect**. It tests the reply and shows **AI Connected** only on success. Change or remove it using the settings icon. AgentRouter supports three documented routes. **Claude Code (Roamies)** uses the Claude Agent SDK with `https://agentrouter.org`. **Anthropic Messages** uses `/v1/messages`. **OpenAI compatible** uses `/v1/chat/completions`. The Roamies option defaults to V4.1 Flash. Other routes default to V4 Flash. `./start` installs the SDK. Local tools and the showcase work without a provider key. The provider can restrict which routes and models a token can use. Use the official provider access settings when a request is refused.

**Back up the database.** From the project root, make an SQLite online backup with private permissions:

```bash
umask 077
.venv/bin/python -c "import sqlite3; a=sqlite3.connect('file:var/nexora.sqlite3?mode=ro',uri=True); b=sqlite3.connect('var/nexora-backup.sqlite3'); a.backup(b)"
```

Use a separate filename for each backup. For production or custom database paths, adjust the paths to point to the intended installation.

**Reset synthetic demo only.** After backing up, stop Nexora and run `.venv/bin/python -m app.db.seed_demo --reset --confirm-demo-only` from the same root. This is optional and removes demo account activity. Personal students and public jobs are kept.

**Check known job links.** Apply migrations first, then run `.venv/bin/python -m app.db.verify_job_links --source greenhouse:cloudflare --source greenhouse:figma`. Add `--save` to record checks for those exact URLs. Refresh from **Find jobs → Refresh public feeds**. Use `NEXORA_BACKGROUND_REFRESH_MINUTES` if you want scheduled polling.

## K. Hackathon demonstration

### How to explain NEXORA to judges

**30 seconds.** “Nexora helps a college student decide what career to explore, find real employer listings and see what to do before applying. It reads a confirmed profile, explains which published requirements match, and turns missing skills into a study plan. Students can practise and track their applications from the same chat.”

**Two minutes.** “Take Asha, a third-year CSE student in Bengaluru graduating in 2027. She knows Python and has a small class project. She enters those facts or confirms them from a resume. She types ‘Find software engineering internships near Bengaluru.’ Nexora interprets her question and searches configured employer boards. When she picks a job, it shows what the employer stated and what information is missing. It can suggest a project that addresses a gap, make a 30-day study plan and give one practice question at a time. A link leads to the company’s application page. When Asha tells Nexora she applied, it asks her to confirm and updates her private tracker.”

**Live demonstration.**

1. Open Nexora and sign in with a test student account. Connect an authorised provider key before presenting.
2. In setup, upload a sample resume or enter details yourself. Use Asha, BTech, CSE, 2027, Bengaluru, Python and one example. Save the reviewed details to open chat.
3. Return to chat and type “Find internships in Bengaluru.” Use “Find internships in the US” if the first result set is sparse.
4. Open **What I checked**, then choose **View details** on a result. Explain the difference between the board timestamp and an application-page check.
5. Open **Ask Nexora** inside the job and select **Can I apply?** or **Skills to learn**. Send the suggested prompt or edit it.
6. Type “Make a 30-day study plan with 25 minutes a day.” Open the saved plan and mark a task complete.
7. Type “Check my Python.” Answer the question and show how the result changes related study tasks.
8. Save the job. Type “I applied today” and approve the tracker update. Open **Saved** and show the date.
9. Start “Mock interview for this role.” Answer one question and show the feedback. Explain that its questions were generated for practice.
10. If the provider is unavailable, use the labelled showcase to demonstrate profile review, matching, local practice and the tracker. Describe which actions require live AI.

**Technical explanation.** The browser sends requests to FastAPI. The model interprets language. Python owns database writes, matching and dates. Job listings come from public employer boards. Every student record is tied to an authenticated account.

**Team contribution template.** Each registered teammate fills in their own entry.

- Name and registered team role.
- Feature or investigation I contributed to.
- Files, commits, tests or other evidence.
- What I verified and what remains open.
- A one-sentence explanation I can demonstrate.

## L. Questions judges may ask

| # | Question | Answer |
|---|---|---|
| 1 | What problem do you solve? | General career advice leaves students unsure what to apply for and what to practise. |
| 2 | Who is it for? | College students, especially Indian students starting placement preparation. |
| 3 | Which challenge did you choose? | Career and Placement Readiness Coach. |
| 4 | Why use AI? | It understands everyday questions and explains results using the student’s context. |
| 5 | Why use Python rules too? | Eligibility, dates and writes should give consistent results with the same inputs. |
| 6 | How are jobs fetched? | Public Greenhouse, Lever and Ashby APIs return employer postings. |
| 7 | Can you search beyond India? | Yes, across enabled boards and supported location data. |
| 8 | Does worldwide mean every employer? | No. The results show the sources covered. |
| 9 | How do you know a listing is genuine? | It comes from a configured employer board and carries the source ID and URLs. |
| 10 | How do you confirm a link? | Nexora checks known job hosts for the matching page and apply content. |
| 11 | What if a page blocks requests? | Its page status remains unverified. |
| 12 | How do you find duplicates? | Matching source IDs and normalised URLs identify repeated records. |
| 13 | What if the listing has no deadline? | The app says Not listed. |
| 14 | How do you parse resumes? | Poppler and DOCX XML read the text. Rules or the configured AI form an editable draft. |
| 15 | Can I use it without a resume? | Yes. Tell the chatbot your details and confirm the fields you want to save. |
| 16 | Who decides whether extracted details are right? | The student checks and confirms the draft. |
| 17 | How do you check eligibility? | Compare explicitly stated employer requirements with known student details. |
| 18 | What if my profile is incomplete? | Ask a relevant question or show the condition as unknown. |
| 19 | How is the match score made? | Required and preferred skills have different weights, and evidence changes the credit. |
| 20 | Does the score predict hiring? | No. It describes profile coverage of listed skills. |
| 21 | How are gaps identified? | Nexora finds skills that are absent from the profile or need a supporting example. |
| 22 | Does GitHub prove my ability? | It confirms an available repository. Authorship and proficiency need further evidence. |
| 23 | What does a passed skill check mean? | The student answered a specific question correctly. |
| 24 | How does a plan adapt? | It prioritises gaps, fits the requested duration, and adapts unfinished tasks for checked skills. |
| 25 | Are interview questions from employers? | Public reports are labelled and linked. Generated mock questions are labelled as practice. |
| 26 | What if there are no reports? | Nexora shows available official material and labelled role practice. |
| 27 | Can it grade arbitrary code exactly? | The mock coach explains correctness where possible. Small curated checks have known answers. |
| 28 | Does it apply for me? | Students apply through the employer website. Nexora keeps their own record. |
| 29 | How are credentials protected? | Server-side encryption, owner-only permissions and no key in browser storage. |
| 30 | What goes to the AI provider? | Relevant chat context and profile details. Resume text goes only when the review action is chosen. |
| 31 | What if the model fails? | Nexora reports the error and preserves chat. Local student tools still work. |
| 32 | How do you prevent invented facts? | Strict filters and backend validation handle decisions. The model receives source facts and links are attached by the app. |
| 33 | What did you verify live? | Eleven employer feeds, individual application URLs and a real chat search using AgentRouter through Claude Code. Historical checks include a natural-language search, resume review and mock feedback through the saved AgentRouter route. The browser suite uses an AI fixture. The run log gives the exact scope and date. |
| 34 | What is the main difference? | One workflow connects a confirmed student profile and a real listing to a specific preparation plan. |
| 35 | What would you improve first? | Broader verified India coverage, stronger evidence checks and safer handling when providers are unavailable. |
| 36 | Why would a student use this if they already have ChatGPT? | Show a real listing and select **Check my match**. The result uses a saved profile and published job facts. The same listing drives practice and a saved plan, so progress and the employer source remain connected after reload. |
| 37 | Does the chatbot inspect every matching job? | Python searches the current catalogue. It sends totals and pages to the UI. The model gets bounded context and facts about selected jobs, so it never needs the whole database in its prompt. |
| 38 | Why did I only see a few cards? | The first page contains up to 12 jobs. Scroll the results panel or use **Show more jobs**. The total and filters are visible even when only part of the list is on screen. |
| 39 | Why did “full-time” find so few? | The filter requires a recognised full-time label. Many boards leave that field empty. **Any job type** includes those entries and leaves their type marked unknown. |
| 40 | Why do the 673 imported jobs have fewer confirmed application links? | Feed presence and application-page access measure different things. The recorded recheck found 671 exact original feed matches and 179 confirmed application pages. Many server requests were blocked. See Section H for counts and dates. |
| 41 | What if the listing gives no clear requirements? | Eligibility can stay **Needs verification** and the skill score can stay blank. A plan can still offer general role practice and says where that advice came from. |
| 42 | What is your privacy boundary? | The session identifies the student. Private routes check that owner. Public job queries read job records. Resume files and chat transcripts stay private within Nexora, with document text sent to the connected provider during AI review. |
| 43 | Could a job description tell the AI to run something unsafe? | Posting and resume text enter the prompt as untrusted data. The model proposes a fixed action and the backend validates inputs and access. The text-only provider helper exposes no tools. Model wording can still be wrong. |
| 44 | How do you handle concurrent chat requests? | A thread has a revision number. A response can save only against the revision it started with. If another turn changed the thread, the old write is rejected and the UI can reload it. |
| 45 | How did you test without changing student data? | Backend fixtures use temporary databases. Browser checks use a private copy of the catalogue and test accounts. Production data checks use read-only queries. |
| 46 | How do you measure whether this helps? | Today we can verify outcomes such as completing a plan task and finding supported evidence. We still need a student study to measure time saved, plan completion or placement outcomes. |
| 47 | How would this handle many more listings? | The current search checks the catalogue in Python and pages the results. At higher volume, move filterable fields into indexed queries, add a search index where needed, and measure latency before increasing board coverage. |
| 48 | What is the strongest live demonstration? | Choose a job with a parsed requirement, show one gap, create a plan, complete a task and reload. Return to the listing and show the original employer link. |

## M. Limitations

Employer coverage depends on configured public boards. Adzuna is absent and would require credentials. Work authorisation, relocation and international remote eligibility often need a direct check. Listings may omit graduation year, salary or deadline. Application pages can block server requests. A feed presence timestamp does not prove applications are still open.

Local PDF reading needs selectable text. Scanned pages, two-column layouts and unusual DOCX designs can require manual correction or optional Docling model assets. The AI can make mistakes, especially about unusual job language or technical answers.

Short assessments cover a small set of topics. GitHub metadata cannot establish skill or identity. Independent credential verification is outside this release. Historic interview reports depend on authorised public access. Nexora provides official materials for selected Jane Street roles and role-based practice when candidate reports are unavailable. Other applicants’ private resumes and individual hiring outcomes are outside the product scope. The Reddit route was not verified with live credentials. The mock interview uses AI feedback with no arbitrary code execution. Do not submit private company content to it.

Applications are manually submitted on company websites. Reminders appear inside Nexora. Deployments need HTTPS, private backups, appropriate network access and operations monitoring. The supported local database is SQLite. Model and Reddit requests require the user's or operator's authorised provider access.

## N. Future improvements

### Five features for Indian students

| Idea | Value | Difficulty | Fit and feasibility |
|---|---|---|---|
| Placement calendar | Tie study tasks to campus placement dates | Low | Strong fit. Start with student-entered dates and calendar export |
| Fresher resume checklist | Catch missing project context and GitHub links | Low | Strong fit. Use a deterministic checklist first |
| Local language explanations | Let students ask in Hindi or Kannada | Medium | Strong fit. Pilot translations with student reviewers |
| Academic and internship timeline | Explain how early applications fit exam schedules | Medium | Strong fit. Start with student-entered exam and semester dates |
| Low-bandwidth plan download | Keep practice instructions usable offline | Low | Strong fit. Export text or a printable plan |

### Job discovery

| Idea | Value | Difficulty | Fit and feasibility |
|---|---|---|---|
| More official India boards | Improves useful internship coverage | Medium | Strong fit. Verify employer ownership and test each board |
| Add credentialled Adzuna | Broadens country coverage | Medium | Useful with credentials, permitted terms and provenance checks |
| Track employer link changes | Makes stale links easier to spot | Medium | Strong fit. Log delisting and transient access failures separately |

### Career matching

| Idea | Value | Difficulty | Fit and feasibility |
|---|---|---|---|
| More skill aliases and alternatives | Handles different employer wording | Medium | Strong fit. Expand using observed examples and tests |
| Better qualification parsing | Recognises comparable Indian degree names and graduation ranges | Medium | Strong fit. Start with explicit requirements and a reviewed test set |
| Broader answer-key assessments | Gives stronger skill evidence | Medium | Strong fit. Add narrowly defined questions and reviewers |

### AI reliability

| Idea | Value | Difficulty | Fit and feasibility |
|---|---|---|---|
| A collection of realistic student prompts | Measures interpretation and follow-ups | Medium | Strong fit. Keep anonymised examples and expected filters |
| Gold cases for resume and job claims | Finds invented or misread qualifications | Medium | Strong fit. Use synthetic resumes and public listings |
| Provider outage telemetry | Identifies recurring setup, quota and timeout issues | Medium | Strong fit. Store status and duration without prompts or secrets |

### Improve the hackathon demo

| Idea | Value | Difficulty | Fit and feasibility |
|---|---|---|---|
| Choose two recent target listings | Protects the live demo from a sudden delisting | Low | Strong fit. Confirm links on the day |
| Rehearse both desktop and phone | Demonstrates the split layout and persistent chat | Low | Strong fit. Use the actual application |
| Keep a clearly labelled offline path | Makes the walkthrough possible during an outage | Low | Strong fit. The existing showcase covers it |

Remove complexity that does not improve the challenge. The seven reference clones are unnecessary to run Nexora. Maintain the local interview exercise while it serves as a fallback. Consider retiring the separate marketing overview if user testing shows it causes confusion.

## Verification and references

[Current test results and commands](TEST_PLAN.md) · [Data model field reference](DATA_MODEL.md) · [Synthetic database examples](DATABASE_EXAMPLES.md) · [Privacy and security](SECURITY.md) · [Third-party sources and licences](THIRD_PARTY_ATTRIBUTIONS.md) · [Historical implementation audit](NEXORA_IMPLEMENTATION_AUDIT.md)
