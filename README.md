# Nexora CareerBridge

Nexora helps students explore careers, review resume evidence, compare it with published job requirements, build a preparation roadmap, and track applications. The public showcase and editable demo workspaces use five synthetic student profiles.

## Start locally

Use Python 3.11 or newer, Node.js 22.12 or newer, and npm. Install `poppler-utils` for local PDF parsing. DOCX parsing uses the Python standard library.

```bash
cd ~/Downloads/Nexora
./start
```

The first run installs Python and frontend dependencies, upgrades the SQLite schema, and prepares the synthetic templates. Open [Nexora](http://127.0.0.1:5173/), the [interactive showcase](http://127.0.0.1:5173/showcase), or [Demo mode](http://127.0.0.1:5173/demo). The API health endpoint is at [localhost:8087](http://127.0.0.1:8087/api/health).

Use **Arjun Vale** to try eligibility, roadmap progress, application tracking, and the reminder inbox. Use **Mira Rowan** to try the workflow without a resume. In a personal workspace, choose **Opportunities → Refresh public feeds** to import the current employer listings. Apply through the employer’s original link and record the status in Nexora.

## Configuration

Copy `.env.example` to `.env` to override the defaults. The SQLite database is `var/nexora.sqlite3`. Use `NEXORA_DEMO_ENABLED=false` for a private installation. The optional PostgreSQL URL uses the SQLAlchemy dialect and driver you install, for example `postgresql+psycopg://…`. SQLite is the verified local configuration.

Local coaching, resume parsing, career discovery, interview practice, and public feeds require no API keys. External writing suggestions require `NEXORA_AI_PROVIDER=openai-compatible`, `NEXORA_AI_API_KEY`, and `NEXORA_AI_MODEL`. Enter the provider URL in `NEXORA_AI_BASE_URL`. The user must opt in for each request. The optional Docling adapter requires a separate Docling installation and local model assets, then `NEXORA_RESUME_PARSER=docling`.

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
