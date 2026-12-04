# Verification commands

Run from the repository root.

```bash
.venv/bin/python -m pytest -q
npm --prefix frontend run build
.venv/bin/alembic check
```

Use `./start` and run `npm --prefix frontend run test:e2e` in another terminal for the basic Chromium regressions. Set `NEXORA_CHROMIUM=/usr/bin/google-chrome` when using the installed Chrome binary. Set `NEXORA_E2E_LIVE=1` for the browser test against an imported employer catalogue.

Run the full browser suite against a disposable SQLite copy, with the explicitly mocked AI provider:

```bash
umask 077
qa_dir=$(mktemp -d /tmp/nexora-qa.XXXXXX)
.venv/bin/python -c "import sqlite3,sys; sqlite3.connect('file:var/nexora.sqlite3?mode=ro',uri=True).backup(sqlite3.connect(sys.argv[1]))" "$qa_dir/check.sqlite3"
NEXORA_DATABASE_URL="sqlite:///$qa_dir/check.sqlite3" NEXORA_PUBLIC_ORIGIN=http://127.0.0.1:5174 NEXORA_BOARDS_MAX_AGE_MINUTES=1440 .venv/bin/python -m uvicorn tests.chat_browser_fixture:app --port 8088
```

In a separate terminal, run `NEXORA_API_PROXY=http://127.0.0.1:8088 npm --prefix frontend run dev -- --port 5174 --strictPort`. Then run:

```bash
NEXORA_TEST_AI_FIXTURE=1 NEXORA_E2E_LIVE=1 NEXORA_TEST_URL=http://127.0.0.1:5174 NEXORA_CHROMIUM=/usr/bin/google-chrome npm --prefix frontend run test:e2e
```

The final run passed **22 backend tests, five Chromium scenarios, TypeScript/Vite production build and Alembic schema checks**. In-chat resume and certificate review, one-question profile intake, local PDF and DOCX parsing, account isolation, encrypted key handling, application confirmation, world-region filters, study plan adaptation, interview progression and browser layout were exercised. Mock provider tests exercise the interface, request protocol and error states. Live AgentRouter inference passed using a saved authorised connection, the Claude Code route and DeepSeek V4.1 Flash. It interpreted a remote internship query and returned a written answer. A separate live chat API run with a synthetic student found three Bengaluru internships and returned a provider-written answer. A second live run saved a 30-day plan with 25 minutes per weekday and returned mock interview feedback for a synthetic student. The direct DeepSeek route and Reddit candidate reports have not been verified with authorised credentials.

Eleven real employer boards responded in the integration run. The original listing recheck and individual page checks are documented in the [master guide](NEXORA_MASTER_GUIDE.md#h-job-data). For a separate application-page check use `.venv/bin/python -m app.db.verify_job_links --source greenhouse:cloudflare --source greenhouse:figma`. Add `--save` to update stored checks. Use a disposable copy for automated tests that create or delete users.
