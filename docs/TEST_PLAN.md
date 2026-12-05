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

## Earlier integration run on 5 December 2026 IST

- **Backend:** 25 pytest tests passed. Coverage includes account isolation, PDF and DOCX parsing, invalid files, partial AI drafts, saving a local draft after a provider failure, application confirmation, reminders, interview turns and migration of the existing chat.
- **Chromium:** All five scenarios passed. Checked first sign-in, both profile setup paths, invalid key handling, resume and certificate review, chat history and deletion, jobs panel sizing and scrolling, mobile views, job detail links, tracker changes, a saved study plan, notifications and all 11 demo stages. Browser AI replies use an explicit fixture. Employer job results use a copy of the imported catalogue.
- **Production build:** TypeScript and Vite passed. Vite reported one entry bundle above its 500 kB warning threshold.
- **Migration:** Alembic revision 0006 is current and `alembic check` found no unexpected schema changes. A row-by-row comparison with the pre-migration backup confirmed that every original record survived, including the legacy conversation. SQLite integrity and foreign key checks passed.
- **Live AgentRouter:** The saved Claude Code connection with DeepSeek V4.1 Flash completed a DOCX review, natural-language Bengaluru internship search, selected-job study plan, mock interview question and feedback, resume suggestions and a separate 20-day quant study plan. Tests used synthetic student data on a disposable copy. The direct DeepSeek route was exercised with fixtures. A live direct key was unavailable.
- **Live data:** All 11 company boards responded. The public Jane Street trading guide, software interview guide, mock interview page and PDF answered HTTP 200. Reddit candidate reports require authorised API credentials. The selected Rubrik application page remained unverified by the server check.
- **Original imports:** The publisher recheck matched 671 of 673 IDs and original URLs. The first read-only page check confirmed 184. A second run recorded 179 confirmed pages, 489 HTTP 403 responses and five checks without an HTTP response in the live database. All records were retained. See the [master guide](NEXORA_MASTER_GUIDE.md#h-job-data) for the source breakdown.

Run application-page checks with `.venv/bin/python -m app.db.verify_job_links --source greenhouse:cloudflare --source greenhouse:figma`. Add `--save` to record the result for the current catalogue. Use a disposable copy for automated tests that change user data.

## Search and study-plan follow-up

- The two reported messages were run against a copy of the real catalogue. The general request checked and matched 2,812 records. The correction excluded recognised internships and returned 2,638. The test also fetched chat results past position 2,040.
- The live AgentRouter connection interpreted a full-time India software query, a worldwide search and a Bengaluru refinement. The India search had no confirmed full-time matches. “Any job type” returned 15 relevant listings there. The worldwide full-time query returned 195. Missing job types stayed labelled.
- The same live check created a 20-day plan at 25 minutes a day from a selected job and through chat, then completed and annotated a task. It adjusted the schedule and checked that progress remained. It also verified a live DOCX AI draft and mock interview feedback with a synthetic student.
- The API returned HTTP 500 for a selected-job plan because the plan was flushed to SQLite before setting its role. The fixed path fills the plan before insertion. Broad search and explicit study-plan prompts completed without an AI key.
- **Regression suite:** 26 pytest tests and five Chromium scenarios passed. Chromium uses an AI fixture. The Vite build passed with its entry chunk size warning. The database schema stays at revision 0006.

## Job-to-study workflow check on 5 December 2026 IST

| Check | Result |
|---|---|
| Backend | 28 pytest tests passed. The new checks cover no-experience eligibility, branch aliases, supported plan resources, practice without AI, retained skill-check feedback, and leaving explicit full-time and pay filters in place. |
| Browser | All five Chromium scenarios passed on a disposable catalogue copy with an AI fixture. The new assertions cover practice priorities in job details, a plan linked to the original listing, and starting and completing a local skill check from a plan. |
| Production build | TypeScript and Vite passed. The main JS bundle is about 648 kB minified and 206 kB gzip. It still triggers Vite's 500 kB warning. |
| Database | Alembic reports revision 0006 at head and no schema differences. The live database passed the SQLite quick check and had zero foreign-key violations. The verification used read-only queries and disposable copies. |
| Live AgentRouter | A structured connection check passed through Claude Code with DeepSeek V4.1 Flash. With a synthetic student, the prompt to find software engineering internships in Bengaluru checked 2,812 catalogue records and found one matching result. The same listing produced a match and a 20-day plan. After a task update, rereading the plan confirmed completion persisted. |
| Live public boards | All 11 configured boards responded with 2,809 mappable records before deduplication. This was a read-only fetch. The stored catalogue was left as it was. Feed records and verified application pages are separate measures. |

Run figures describe the snapshots and prompts tested. Direct DeepSeek and authorised Reddit access were outside this live check. The original 673 listing recheck is recorded above.
