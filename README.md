# Nexora CareerBridge

Nexora CareerBridge opens in a chat workspace for students. Use it to find employer listings, check which requirements apply to you, improve your resume and prepare for interviews. The public showcase and editable demo workspaces use five synthetic student profiles.

## Start locally

Use Python 3.11 or newer, Node.js 22.12 or newer, and npm. Install `poppler-utils` for local PDF parsing. DOCX parsing uses the Python standard library.

```bash
cd ~/Downloads/Nexora
./start
```

The first run installs Python and frontend dependencies, upgrades the SQLite schema, and prepares the synthetic templates. Open [Nexora](http://127.0.0.1:5173/), the [interactive showcase](http://127.0.0.1:5173/showcase), or [Demo mode](http://127.0.0.1:5173/demo). The API health endpoint is at [localhost:8087](http://127.0.0.1:8087/api/health).

Use **Arjun Vale** to try eligibility, roadmap progress, application tracking, and the reminder inbox. Use **Mira Rowan** to try the workflow without a resume. In a personal workspace, search in chat or open **Tools → Find jobs → Refresh public feeds**. Chat refreshes employer boards when their last check is older than the configured interval. Apply through the employer’s original link and record the status in Nexora.

## Configuration

Copy `.env.example` to `.env` to override the defaults. The SQLite database is `var/nexora.sqlite3`. Use `NEXORA_DEMO_ENABLED=false` for a private installation. The optional PostgreSQL URL uses the SQLAlchemy dialect and driver you install, for example `postgresql+psycopg://…`. SQLite is the verified local configuration.

## Connect DeepSeek

Create a student account or sign in, then paste a key from [DeepSeek Platform](https://platform.deepseek.com/api_keys) into **Connect DeepSeek to chat**. Select **Connect**. Nexora makes a test request to the official chat API using **deepseek-v4-flash**. After the check succeeds, the form is replaced by **AI Connected**. Use its settings icon or **Tools → Settings** to replace or remove the key.

Nexora saves the key per student in a private server file under `var/deepseek-keys/` for the default SQLite database. You can set `NEXORA_DEEPSEEK_SECRETS_DIR` to an external directory with mode `0700`. A conversation sends the message, relevant profile information and selected listing data to DeepSeek. The separate **Read with DeepSeek** action sends resume text for review. Local resume extraction is always available, and both drafts require confirmation.

Chat keeps the conversation and search filters in the student account. On a laptop, jobs open beside the conversation. On a phone, use **Chat** and **Jobs** to switch views. **What I checked** lists the sources and operations behind a reply. Employer links open externally. Use **My applications** to record the outcome and set in-app reminders.

The default employer boards are Cloudflare, Figma, Groww, Rubrik, Tower Research Capital, Jane Street and Stripe. A listing's date is when Nexora saw it in the feed. Missing employer requirements remain unknown. Candidate-reported interview discussions require optional authorised Reddit Data API credentials. Without them, chat offers clearly labelled AI-generated practice.

## Existing student tools

Local coaching, resume parsing, career discovery, interview practice, and public feeds work without a DeepSeek key. External writing suggestions require `NEXORA_AI_PROVIDER=openai-compatible`, `NEXORA_AI_API_KEY`, and `NEXORA_AI_MODEL`. Enter the provider URL in `NEXORA_AI_BASE_URL`. The user must opt in for each request. The optional Docling adapter requires a separate Docling installation and local model assets, then `NEXORA_RESUME_PARSER=docling`.

## Seed and reset demo records

Run the commands from the project directory. If you use a custom `.env`, export its settings in the shell before running the seed command so it uses the intended database.

```bash
.venv/bin/python -m app.db.seed_demo
.venv/bin/python -m app.db.seed_demo --reset --confirm-demo-only
```

The reset removes demo-flagged accounts and synthetic catalogue sources before recreating the templates. Personal accounts and public feed imports are preserved. The fastest way to start over in the UI is to open the same persona again from [Demo mode](http://127.0.0.1:5173/demo).

## Verification and design

- [Test plan](docs/TEST_PLAN.md)
- [Data model](docs/DATA_MODEL.md) and [ER diagram](docs/ERD.md)
- [Demo data coverage](docs/DEMO_DATA_COVERAGE.md) and [example records](docs/DATABASE_EXAMPLES.md)
- [Repository contributions](docs/INTEGRATION_MAP.md)
- [Privacy and security](docs/SECURITY.md)
