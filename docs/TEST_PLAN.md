# Verification

Run from the Nexora project directory.

```bash
.venv/bin/alembic upgrade head
.venv/bin/alembic check
.venv/bin/python -m app.db.seed_demo
.venv/bin/python -m pytest -q
npm --prefix frontend run build
```

Start the real web processes with `./start`. In a separate shell, verify `http://127.0.0.1:5173/api/health` and `/api/showcase`. Run `npm --prefix frontend exec -- playwright install chromium` once if Chromium is unavailable. To use a compatible installed browser, set `NEXORA_CHROMIUM` to its executable path.

```bash
npm --prefix frontend run test:e2e
NEXORA_E2E_LIVE=1 npm --prefix frontend run test:e2e
```

Refresh public feeds in the UI before running the live case. It uses a Cloudflare listing already stored in the catalogue and checks the link and tracking workflow. The browser suite isolates sessions and writes screenshots to `test-output/verified/`.

| Workflow | Verification |
| --- | --- |
| Beginner | Register, manually edit education, explore careers, select a role and generate a plan |
| Resume | Live PDF extraction, browser DOCX review and confirmation, persisted versions and cross-account access checks |
| Opportunity discovery | Live Cloudflare and Figma imports, browser search, source link, saved real listing and manual status update |
| Eligibility and missing evidence | Browser comparison for a seeded job and unit checks for unknown, met and unmet criteria |
| Learning | Generate a roadmap and reload completed tasks |
| Applications and reminders | Stage updates, read state across reloads, repeat acknowledgement, stale reminder and cross-account checks |
| Showcase | Click all 11 stages, open its working screen, try personas, inspect desktop and 390px mobile layouts, and check overflow at 320px |
| Error and empty states | Recover from a failed showcase response, clear empty filters, reject unsupported/unreadable documents and fall back after invalid AI output or timeout |
| Storage | Migrate existing data, rerun the seed, preserve records, and check deletion cascades |

Upstream link and pay data depend on the employer feed. The current prototype uses manual refresh, in-app reminders and local text interview practice. External provider credentials and a Docling model install are optional.
