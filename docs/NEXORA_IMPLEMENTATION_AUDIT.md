# NEXORA implementation audit

This audit describes the original Git checkpoint `fcbe2cc` before the chat upgrade. I used a read-only connection to inspect the original SQLite database. Test accounts, migrations, browser screenshots and source refreshes ran against disposable copies or test databases.

### A. Overall completion

- **Total features and checks:** 183
- ✅ COMPLETED · **90**
- 🟡 PARTIALLY COMPLETED · **43**
- ❌ NOT IMPLEMENTED · **47**
- ⚪ NOT VERIFIED · **3**

Counts include explicitly requested backend, UI, privacy scenarios, showcase stages and tests. Several rows cover different surfaces of the same capability.

### B. Feature checklist

File references refer to the original checkpoint. Browser 1–4 refer to the four cases in `frontend/tests/browser.mjs`. Paths beginning with `pages/` are under `frontend/src/`.

| Feature | Status | Evidence / File path | What is missing |
|---|---|---|---|
| **Student account and profile** | | | |
| Student registration | ✅ COMPLETED | app/main.py:171, browser 2 | Personal email and password registration |
| Student login | ✅ COMPLETED | app/main.py:186, backend auth | Session issuance and invalid-password rejection |
| Student profile creation | ✅ COMPLETED | app/main.py:181, browser 2 | Created automatically with registration |
| College, degree, branch and graduation year | ✅ COMPLETED | app/schemas.py:34, pages/profile.tsx, backend resume workflow | Stored and editable fields |
| Manual profile creation | ✅ COMPLETED | pages/profile.tsx, browser 2 | Saved without a resume |
| Profile editing | ✅ COMPLETED | app/main.py:242, browser 2 | Updates persisted on reload |
| Student preferences and career interests | ✅ COMPLETED | app/schemas.py:34, pages/preparation.tsx, browser 2 | Student can save interests and a target |
| **Resume** | | | |
| PDF upload | ✅ COMPLETED | app/main.py:260, app/services/resumes.py:18, local PDF smoke check | Text-based PDF |
| DOCX upload | ✅ COMPLETED | app/main.py:260, browser 2, backend resume workflow | Synthetic file went through real upload |
| Resume text extraction | ✅ COMPLETED | app/services/resumes.py:18, PDF and DOCX checks | Poppler and DOCX XML |
| AI-based information extraction | ❌ NOT IMPLEMENTED | app/services/resumes.py:72 | No LLM extracts profile fields in the baseline |
| Education extraction | 🟡 PARTIALLY COMPLETED | app/services/resumes.py:86 | Recognises a limited set of degree names, headings and years |
| Technical skills extraction | 🟡 PARTIALLY COMPLETED | app/services/resumes.py:97, backend resume workflow | Fixed skill vocabulary and keyword matching |
| Project extraction | 🟡 PARTIALLY COMPLETED | app/services/resumes.py:92, demo DOCX | Depends on recognised headings and truncates rows |
| Experience extraction | 🟡 PARTIALLY COMPLETED | app/services/resumes.py:94, demo DOCX | Collects section lines. Years worked require manual entry |
| Structured profile generation | ✅ COMPLETED | app/services/resumes.py:100, browser 2 | Builds a draft from extracted fields |
| Confirm and edit extracted information | ✅ COMPLETED | app/main.py:297, browser 2 | Upload leaves saved profile unchanged until confirmation |
| Incomplete resumes or missing information | 🟡 PARTIALLY COMPLETED | app/services/resumes.py:72, tests/test_workspace.py:93 | Blank fields and manual fallback work. No targeted questions |
| Create a profile without a resume | ✅ COMPLETED | app/main.py:242, browser 2 and backend empty-resume case | Manual save works |
| **Career discovery** | | | |
| Career suggestions | ✅ COMPLETED | app/services/career.py:58, browser 2 | Nine curated paths ranked by profile and selected interests |
| Student unsure of career | 🟡 PARTIALLY COMPLETED | pages/preparation.tsx:12, browser 2 | Can explore a catalogue through interest choices. No conversational guidance |
| Career questions and answers | ❌ NOT IMPLEMENTED | frontend/src/main.tsx, app/main.py:312 | No open-ended career chat |
| Career explanations | ✅ COMPLETED | app/services/career.py:58, browser 2 | Built-in descriptions, qualifications and exploration suggestions |
| Recommendations from interests and skills | ✅ COMPLETED | app/services/career.py:58, browser 2 | Rule-based interest and skill matching |
| **Jobs and internships** | | | |
| Real job and internship records | ✅ COMPLETED | var/nexora.sqlite3, original feed IDs, browser 4 | 538 Cloudflare and 135 Figma listings. 16 classified internships |
| External API integration | ✅ COMPLETED | app/services/sources.py:113, official feeds queried | One provider family |
| Supported job sources | ✅ COMPLETED | app/config.py:12, authenticated sources API | Configured company Greenhouse boards |
| Greenhouse | ✅ COMPLETED | app/services/sources.py:198, both live feeds | Employer-published jobs |
| Lever | ❌ NOT IMPLEMENTED | app/services/sources.py | No connector |
| Ashby | ❌ NOT IMPLEMENTED | app/services/sources.py | No connector |
| Other company career sources | ❌ NOT IMPLEMENTED | app/services/sources.py, docs/THIRD_PARTY_ATTRIBUTIONS.md | Additional Greenhouse boards configurable. No other provider implemented |
| Title, company and description extraction | ✅ COMPLETED | app/services/sources.py:141, SQLite rows | Company comes from operator board label. All original rows have descriptions |
| Original URL storage | ✅ COMPLETED | app/db/models.py:76, SQLite and feed comparison | All 673 stored URLs match publisher feed URLs |
| Application URL storage | 🟡 PARTIALLY COMPLETED | app/db/models.py:76, pages/opportunities.tsx | One combined listing and apply URL. No separate application field |
| Location and work type | 🟡 PARTIALLY COMPLETED | app/services/sources.py:141, SQLite counts | Location exists on all rows. Some values are work labels only. Workplace filled for 407 and employment for 16 |
| Eligibility information | 🟡 PARTIALLY COMPLETED | app/services/sources.py:156, app/services/career.py:72 | Supported structured metadata only. No structured eligibility fields populated on the original imports |
| Graduation-year requirements | 🟡 PARTIALLY COMPLETED | app/services/sources.py:169, tests/test_workspace.py:130 | Logic works with structured years. Zero populated original rows |
| Required and preferred skills | 🟡 PARTIALLY COMPLETED | app/services/sources.py:90, SQLite JSON audit | Curated vocabulary and headings. 81 records had required skills and 100 had preferred skills. Neither field populated for Figma |
| Salary and stipend | 🟡 PARTIALLY COMPLETED | app/services/sources.py:186, SQLite counts | 81 Figma pay records. No original Cloudflare pay values |
| Application deadlines | 🟡 PARTIALLY COMPLETED | app/services/sources.py:162, backend source fixture | Accepts ISO metadata when present. Zero original rows had deadlines |
| Job publication dates | ✅ COMPLETED | app/services/sources.py:195, SQLite counts | 673 stored publication values |
| Last-verified timestamps | 🟡 PARTIALLY COMPLETED | app/services/sources.py:228, SQLite counts | 673 feed observation times. No individual application-page check |
| Duplicate detection | ✅ COMPLETED | app/services/sources.py:209, backend source fixture, SQLite | Normalises tracking URL params. Zero duplicate canonical URLs in original set |
| Expired and removed job detection | 🟡 PARTIALLY COMPLETED | app/services/sources.py:236, backend source fixture | Passed deadlines and missing IDs on successful refresh. No stale-page check, and original jobs lack deadlines |
| Job refresh | ✅ COMPLETED | app/main.py:381, backend source fixture, original successful imports | Manual refresh only in baseline |
| Search and filtering | 🟡 PARTIALLY COMPLETED | app/main.py:328, browser 4 | Single phrase, fixed fields and a 150-row cap. No natural-language filters |
| Direct external apply links | 🟡 PARTIALLY COMPLETED | pages/opportunities.tsx, browser 4, individual URL audit | UI points to genuine employer links. 242 Cloudflare pages could not be verified in this run |
| **Career matching and skill analysis** | | | |
| Student profile to job matching | ✅ COMPLETED | app/main.py:391, browser 1 | Rules use stored profile and job fields |
| Eligibility checking | 🟡 PARTIALLY COMPLETED | app/services/career.py:72, backend eligibility test | Checks degree, year and experience when structured. Branch, authorisation and nuanced conditions absent |
| Required versus preferred skills | ✅ COMPLETED | app/services/career.py:95, backend eligibility test | Separates and weights groups |
| Missing skill identification | 🟡 PARTIALLY COMPLETED | app/services/career.py:109, browser 1 | Reports skills absent from the profile. Does not determine what a student actually knows |
| Evidence-based matching explanations | 🟡 PARTIALLY COMPLETED | app/services/career.py:99, browser 1 | Links to student-entered notes. Notes are treated as demonstrated without validation |
| Match score calculation | ✅ COMPLETED | app/services/career.py:95, backend test | Required weight 2, preferred weight 1, unsubstantiated claims half credit |
| Distinguishing missing evidence and missing skills | 🟡 PARTIALLY COMPLETED | app/services/career.py:95, backend test | Distinguishes declared from absent and evidence text. No skill assessment proving ability |
| Unclear or unavailable requirements | ✅ COMPLETED | app/services/career.py:119, backend eligibility test | Missing explicit criteria return Needs verification |
| **Preparation and applications** | | | |
| Personalised preparation plan generation | ✅ COMPLETED | app/main.py:412, browser 2 | Rule-generated tasks use role, skills, time and style |
| Roadmap storage | ✅ COMPLETED | app/db/models.py:109, browser 2 | Plan and tasks survive reload |
| Roadmap editing | ✅ COMPLETED | app/main.py:443, pages/preparation.tsx | Regenerate settings and edit task notes. Arbitrary task authoring is absent |
| Progress tracking | ✅ COMPLETED | app/main.py:448, browser 2 | Completion persists |
| Learning recommendations | ✅ COMPLETED | app/services/career.py:125, browser 2 | Curated exercises and resource links. Some topics use a general fallback |
| Interview preparation | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:5, browser 1 | Local text problems by topic. No employer reports or company-specific rounds |
| Mock interview | ✅ COMPLETED | app/main.py:512, browser 1 | Two-question text practice |
| Interview feedback | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:21, browser 1 | Keyword coverage and generic feedback. Does not grade correctness |
| Resume improvement suggestions | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:31, browser 1 | Template advice is real. Deep tailoring requires optional provider that was unverified |
| Project and portfolio feedback | 🟡 PARTIALLY COMPLETED | pages/activity.tsx, app/services/coaching.py:31 | Project notes can be used in coaching. No direct project or portfolio review |
| Save jobs | ✅ COMPLETED | app/main.py:480, browser 4 | Private saved application records |
| Apply through original links | ✅ COMPLETED | pages/opportunities.tsx, browser 4, individual URL audit | External action works for confirmed links |
| Internal applications | ❌ NOT IMPLEMENTED | app/main.py:480, app/db/models.py:135 | The tracker stores self-reported stages only |
| Application status tracking | ✅ COMPLETED | app/main.py:480, browser 1 and 4 | Manual stages and notes persist |
| Assessment tracking | ✅ COMPLETED | app/schemas.py:81, app/services/reminders.py:6, browser 3 workflow | Manual assessment stage and date |
| Interview tracking | 🟡 PARTIALLY COMPLETED | pages/activity.tsx, app/schemas.py:81 | Manual interview stage with shared assessment date. No independent scheduling or interview date field |
| Deadline reminders | 🟡 PARTIALLY COMPLETED | app/services/reminders.py:6, backend reminder test | On-due in-app reminders for saved or preparing jobs. No advance delivery or original imported deadlines |
| Follow-up reminders | ✅ COMPLETED | app/services/reminders.py:6, backend reminder test | Private in-app inbox and persisted acknowledgement |
| Application history | ✅ COMPLETED | app/main.py:151 and 501, browser 1 | Manual stage change history |
| **Company and recruiter** | | | |
| Separate company registration | ❌ NOT IMPLEMENTED | app/main.py:163, app/db/models.py:21 | User model is student-only |
| Separate company login | ❌ NOT IMPLEMENTED | app/main.py:177, frontend/src/main.tsx | No recruiter login or role |
| Company profile creation | ❌ NOT IMPLEMENTED | app/db/models.py | No company model |
| Company verification | ❌ NOT IMPLEMENTED | app/db/models.py, app/main.py | No verification workflow |
| Recruiter accounts | ❌ NOT IMPLEMENTED | app/db/models.py:21 | No role, account type or company membership |
| Job creation by company | ❌ NOT IMPLEMENTED | app/main.py:328, app/services/sources.py | Jobs enter through feeds or synthetic seed |
| Internship creation by company | ❌ NOT IMPLEMENTED | app/main.py:328, app/services/sources.py | No company creation route |
| Edit and delete listed jobs | ❌ NOT IMPLEMENTED | app/main.py:328, frontend/src/main.tsx | No employer listing editor |
| Publish and unpublish company jobs | ❌ NOT IMPLEMENTED | app/db/models.py:76, app/main.py:328 | Import status is not a publishing workflow |
| Company required and preferred skill fields | ❌ NOT IMPLEMENTED | app/db/models.py:90, frontend/src/main.tsx | Imported fields exist. No company input |
| Company eligibility requirements | ❌ NOT IMPLEMENTED | app/db/models.py:90, frontend/src/main.tsx | Imported rules only |
| Company application deadlines | ❌ NOT IMPLEMENTED | app/db/models.py:92, frontend/src/main.tsx | Imported deadline only |
| Recruiter dashboard | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | No company workspace |
| Candidate discovery | ❌ NOT IMPLEMENTED | app/main.py, frontend/src/main.tsx | No candidate endpoints or screen |
| Candidate search | ❌ NOT IMPLEMENTED | app/main.py | No recruiter query |
| Candidate filtering | ❌ NOT IMPLEMENTED | app/main.py | No recruiter filter |
| Candidate skill matching | ❌ NOT IMPLEMENTED | app/main.py:391 | Only student-to-job matching exists |
| Candidate profile review | ❌ NOT IMPLEMENTED | app/main.py:231 | Only current student profile |
| Recruiter resume access controls | ❌ NOT IMPLEMENTED | app/main.py:282, app/security.py | Owner-only downloads work. No recruiter permissions |
| Recruiter requests to contact students | ❌ NOT IMPLEMENTED | app/db/models.py, app/main.py | No contact request records or workflow |
| Student consent and rejection | ❌ NOT IMPLEMENTED | app/db/models.py, app/main.py | No consent records |
| Profile sharing after consent | ❌ NOT IMPLEMENTED | app/db/models.py, app/main.py | No sharing grants |
| Recruiter notifications | ❌ NOT IMPLEMENTED | app/main.py:463 | Student reminders only |
| Application review by recruiter | ❌ NOT IMPLEMENTED | app/main.py:459 | Student tracking only |
| Shortlisting by recruiter | ❌ NOT IMPLEMENTED | app/schemas.py:9 | A student can record a stage. Employers cannot shortlist |
| Interview scheduling by recruiter | ❌ NOT IMPLEMENTED | app/db/models.py:158 | Local practice sessions only |
| Application status management by recruiter | ❌ NOT IMPLEMENTED | app/main.py:480 | Student can record personal status only |
| Recruitment analytics | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | No employer reporting |
| **Student privacy scenarios** | | | |
| Student can use Nexora without a company | ✅ COMPLETED | app/main.py:163, browser 2 | Independent registration and profile flow |
| Discover external jobs without employer joining | ✅ COMPLETED | app/services/sources.py, browser 4 | Public feed imports |
| Company can publish without student access | ❌ NOT IMPLEMENTED | app/main.py, frontend/src/main.tsx | No company publishing scenario exists |
| Profiles private by default | ✅ COMPLETED | app/main.py:101 and 231, backend two-account test | Profiles are session-scoped, resumes owner-checked |
| Toggle recruiter discovery independently | ❌ NOT IMPLEMENTED | app/schemas.py:34 | No visibility option |
| Recruiter sees only eligible opted-in students | ❌ NOT IMPLEMENTED | app/main.py | No recruiter search or opt-in |
| Recruiter can request profile access | ❌ NOT IMPLEMENTED | app/main.py, app/db/models.py | No request workflow |
| Student must approve private sharing | ❌ NOT IMPLEMENTED | app/main.py, app/db/models.py | No sharing workflow exists |
| Student can reject requests | ❌ NOT IMPLEMENTED | app/main.py, app/db/models.py | No requests or decisions |
| Student can apply on external website | ✅ COMPLETED | pages/opportunities.tsx, browser 4, application-page audit | Employer link shown |
| External application represented as manual tracking | ✅ COMPLETED | app/main.py:480, pages/activity.tsx, browser 4 | No submission request fires on opening link or changing stage |
| Access attempts and consent decisions recorded | ❌ NOT IMPLEMENTED | app/main.py:43, app/db/models.py:168 | Selected successful student changes audited. No access-denial or consent event logging |
| **Shared AI and backend** | | | |
| AI model integration | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:43 | Optional API path for text coaching. Only fallback executed in baseline tests |
| Available LLM providers | 🟡 PARTIALLY COMPLETED | app/config.py:14, app/services/coaching.py:43 | Generic OpenAI-compatible provider option. No configured live provider observed |
| Default model configuration | ✅ COMPLETED | app/config.py:14, backend fallback test | Default provider none and model empty. Local suggestions only |
| Resume extraction logic | ✅ COMPLETED | app/services/resumes.py:18 and 72, PDF and DOCX workflow | Default is deterministic. Optional Docling unverified |
| Job description parsing | 🟡 PARTIALLY COMPLETED | app/services/sources.py:44 and 90, SQLite data | HTML text extraction works. Requirement coverage is limited |
| Matching algorithm | ✅ COMPLETED | app/services/career.py:72, backend eligibility test and browser 1 | Weighted deterministic matching |
| Eligibility rules | 🟡 PARTIALLY COMPLETED | app/services/career.py:72 | Models only a subset of employer rules |
| Roadmap generation | ✅ COMPLETED | app/services/career.py:125, browser 2 | Python rules and content library |
| Interview coaching | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:17, browser 1 | Static prompts and keyword scoring. Optional external route unverified |
| AI prompts | 🟡 PARTIALLY COMPLETED | app/services/coaching.py:57 | One external writing prompt. No search, extraction or routing prompts |
| Structured AI outputs | ❌ NOT IMPLEMENTED | app/services/coaching.py:63 | External answer is plain text. Local API JSON is unrelated |
| Error handling | ✅ COMPLETED | tests/test_workspace.py:84 and 194, browser 3 | Corrupt input, failed showcase and unavailable coaching covered |
| Retry handling | 🟡 PARTIALLY COMPLETED | app/services/sources.py:113, app/services/coaching.py:48 | Small bounded retry paths. No background retry queue |
| Database schema | ✅ COMPLETED | app/db/models.py, SQLite inspection, Alembic check | Baseline revision 0002 |
| Database migrations | ✅ COMPLETED | migrations/versions, backend upgrade test | Tested on disposable databases |
| Authentication | ✅ COMPLETED | app/security.py, backend auth, browser 2 | Scrypt and cookie sessions. No account recovery or email verification |
| Role-based permissions | 🟡 PARTIALLY COMPLETED | app/security.py:11, backend two-account test | Owner-based policy. No broader role model |
| File storage | ✅ COMPLETED | app/db/models.py:50, backend DOCX download | Private database blobs |
| API validation | ✅ COMPLETED | app/schemas.py, backend upload and auth tests | Typed bodies and bounded local resume upload |
| Audit logs | 🟡 PARTIALLY COMPLETED | app/main.py:43, app/db/models.py:168 | Only selected actions. No read, denial or consent trail |
| Reminder system | ✅ COMPLETED | app/services/reminders.py, app/main.py:463, browser 1 | In-app due reminders and read state. No external delivery |
| External integrations | 🟡 PARTIALLY COMPLETED | docs/THIRD_PARTY_ATTRIBUTIONS.md, official feeds, app/security.py | Greenhouse and Casbin ran. Other repository references mostly adapted ideas |
| Docling live model | ⚪ NOT VERIFIED | app/services/docling_worker.py | Optional model assets and execution unverified |
| Optional external LLM success | ⚪ NOT VERIFIED | app/services/coaching.py:43, backend provider fixture | No usable provider credentials in the audit |
| PostgreSQL runtime | ⚪ NOT VERIFIED | app/db/engine.py, README.md | Only SQLite exercised |
| **UI and experience** | | | |
| Landing page | ✅ COMPLETED | frontend/src/components/public.tsx:68, browser 1 and 3 | Original marketing page with synthetic preview |
| Login and registration UI | ✅ COMPLETED | frontend/src/components/public.tsx:151, browser 2 and backend auth | Student forms |
| Student dashboard | ✅ COMPLETED | frontend/src/pages/overview.tsx, browser 1 | Aggregates real workspace data |
| Resume upload screen | ✅ COMPLETED | frontend/src/pages/profile.tsx, browser 2 | Upload, review, confirm and file history |
| Career discovery screen | ✅ COMPLETED | frontend/src/pages/preparation.tsx:12, browser 2 | Select interests and explore roles |
| Job search screen | ✅ COMPLETED | frontend/src/pages/opportunities.tsx:12, browser 3 and 4 | Search and fixed filters |
| Job details screen | ✅ COMPLETED | frontend/src/pages/opportunities.tsx:49, browser 1 and 4 | Source metadata and actions |
| Skill-gap screen | ✅ COMPLETED | frontend/src/pages/preparation.tsx:42, browser 1 | Gap and evidence view |
| Career roadmap screen | ✅ COMPLETED | frontend/src/pages/preparation.tsx:66, browser 2 | Editable preparation plan and progress |
| Application tracker UI | ✅ COMPLETED | frontend/src/pages/activity.tsx:37, browser 1 and 4 | Private manual tracker |
| Reminder inbox UI | ✅ COMPLETED | frontend/src/components/reminder-inbox.tsx, browser 1 | Read, reload and reopen |
| Company dashboard UI | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | Missing |
| Job creation screen | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | Missing |
| Candidate discovery UI | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | Missing |
| Recruiter application management UI | ❌ NOT IMPLEMENTED | frontend/src/main.tsx | Missing |
| Responsive layout | ✅ COMPLETED | frontend/src/styles.css, browser 3 | Desktop and mobile including 320px overflow check |
| Navigation | ✅ COMPLETED | frontend/src/components/workspace.tsx, browser 1 and 3 | Working desktop and mobile routing |
| Loading states | ✅ COMPLETED | frontend/src/components/shared.tsx:31, browser 3 | Loading, retry and disabled actions in tested views |
| Error messages | ✅ COMPLETED | frontend/src/components/shared.tsx:28, browser 3 and backend uploads | Showcase retry and readable upload errors |
| Empty states | ✅ COMPLETED | frontend/src/pages/opportunities.tsx:45, browser 3 | Search empty state and clear filters |
| Buttons and forms actually work | 🟡 PARTIALLY COMPLETED | frontend/tests/browser.mjs | Core workflows exercised. Every individual control was not independently run |
| **Eleven-stage showcase** | | | |
| 1. Resume intake | ✅ COMPLETED | frontend/src/components/public.tsx:133, browser 1 and 2 | Stored synthetic DOCX preview. Working upload feature |
| 2. Profile review | ✅ COMPLETED | frontend/src/components/public.tsx:141, browser 2 | Synthetic saved profile preview. Editing confirmed in real API |
| 3. Career discovery | ✅ COMPLETED | frontend/src/components/public.tsx:136, browser 2 | Real local ranking on synthetic profile |
| 4. Job discovery | ✅ COMPLETED | frontend/src/components/public.tsx:135, browser 4 | Synthetic preview. Separate live catalogue exercised |
| 5. Eligibility | 🟡 PARTIALLY COMPLETED | frontend/src/components/public.tsx:134, browser 1 | Synthetic match preview. Limited explicit criteria |
| 6. Skill matching | ✅ COMPLETED | frontend/src/components/public.tsx:134, browser 1 | Synthetic inputs and working matching algorithms |
| 7. Skill gaps | ✅ COMPLETED | frontend/src/components/public.tsx:134, browser 1 | Reuses match preview. Linked gap view is functional |
| 8. Learning roadmap | ✅ COMPLETED | frontend/src/components/public.tsx:137, browser 2 | Stored synthetic progress. Real generation and persistence tested |
| 9. Resume feedback | 🟡 PARTIALLY COMPLETED | frontend/src/components/public.tsx:140, browser 1 | Showcase illustrates input only. Linked local coach produces generic advice |
| 10. Mock interview | 🟡 PARTIALLY COMPLETED | frontend/src/components/public.tsx:139, browser 1 | Seeded question, answer and rubric. Live practice is fixed text by topic |
| 11. Application tracking | ✅ COMPLETED | frontend/src/components/public.tsx:138, browser 1 and 4 | Synthetic timeline preview. Real tracker writes confirmed |
| **Tests and verification** | | | |
| Backend test suite | ✅ COMPLETED | tests/test_workspace.py | 13 passed on archived baseline |
| Frontend tests | ✅ COMPLETED | frontend/tests/browser.mjs, npm build | TypeScript and browser suites passed. No separate unit-test command |
| Browser tests | ✅ COMPLETED | frontend/tests/browser.mjs | Four baseline tests passed, including the live-catalogue scenario |
| Production build | ✅ COMPLETED | frontend/package.json | TypeScript and Vite passed |
| Database migration checks | ✅ COMPLETED | tests/test_workspace.py:159, Alembic | Upgrade and schema check passed on disposable databases |
| API integration checks | 🟡 PARTIALLY COMPLETED | app/services/sources.py, app/services/coaching.py | Both real Greenhouse feeds checked. No successful external LLM, Docling or PostgreSQL call |
| Resume upload tests | ✅ COMPLETED | tests/test_workspace.py, frontend/tests/browser.mjs, PDF smoke | DOCX, PDF, duplicates, invalid types, errors and access controls |
| Job discovery tests | ✅ COMPLETED | tests/test_workspace.py:103, frontend/tests/browser.mjs | Mock feed lifecycle plus browser search against original imported catalogue |
| External URL validation | 🟡 PARTIALLY COMPLETED | Official feed diff and application-page requests | All 673 feed URLs matched. 431 application pages verified |
| Student permission tests | ✅ COMPLETED | tests/test_workspace.py:45 and 141 | Two student sessions and private resume and reminder denial |
| Recruiter permission tests | ❌ NOT IMPLEMENTED | app/main.py, tests/test_workspace.py | No recruiter system or role to test |
| Application workflow tests | ✅ COMPLETED | frontend/tests/browser.mjs | Save a real listing, record manual status, persist changes and navigate reminders |


### C. Actually working features

- Registered a student, signed out and signed in again. A separate account could neither download nor delete that student's resume. Demo reminder data also stayed private across accounts.
- Uploaded and extracted a text-based PDF and DOCX. Edited and confirmed the DOCX draft, then reloaded the profile to confirm persistence. Invalid inputs and an empty document returned usable errors.
- Created a manual profile, explored careers and ran a match on a synthetic posting. Generated a preparation plan and confirmed task completion persisted across reloads.
- Fetched official Greenhouse boards. Searched and saved a real Cloudflare listing through the browser. The application record reflected a student's manual stage update.
- Opened the reminder inbox, marked a reminder read and reloaded. Ran the two-question interview and submitted a text answer. Ran the local resume coach and downloaded an account export.
- Opened all 11 showcase tabs. The tabs display seed data. Their linked student screens run the actual application flows. The job preview is synthetic even though the separate jobs screen accesses employer listings.
- Baseline checks passed with **13 backend tests, 4 Chromium tests, a production build and Alembic checks**. The feed-change tests stubbed responses to cover duplicates, outage and delisting. The coaching tests mocked provider failures. The live browser case used the real imported catalogue and asserted the external link existed. The URL audit issued the separate external requests.

### D. Partially working features

- Resume extraction handles common layouts and a fixed skill vocabulary. Unfamiliar headings, scanned pages and complicated education or work dates have limited coverage. Local parsing cannot verify claims.
- The career picker works from a curated list and profile signals. Free-form counselling was absent. Preparation plans are rule-based and support configuration, task notes and completion, with a limited resource library.
- The original catalogue exposes dates and requirements when the feed supplies fields the parser recognises. It has no scheduled refresh, separate application URL, individual link validation, comprehensive eligibility parser or conversational search. Work arrangement sometimes appears in the location field.
- Matching distinguishes missing profile entries from student-entered claims. A nonempty example influences the score without independent validation. Location preference was advisory and authorisation was unmodelled.
- The two-question text interviews assess keyword coverage. Resume coaching provides local suggestions. Tailored LLM coaching, optional Docling and PostgreSQL were not verified.
- Reminders are calculated from stored dates and show up when due. No external notification delivery, dedicated interview date or recruiter scheduling existed.

### E. Missing features

- Open-ended career and job chat, LLM resume field extraction, structured model outputs and live candidate-reported interview research.
- Lever, Ashby and other employer feed types beyond Greenhouse. Automatic employer-page monitoring and independent profile verification.
- The entire recruiter portal. This includes company identity and verification, recruiter accounts, employer listings and publishing, candidate search and filtering, profile and resume sharing, employer application review, shortlisting, scheduling, notifications and analytics.
- Recruiter opt-in, contact requests, student approval and rejection, sharing grants, consent and access-attempt auditing, and internal applications.

### F. False or unsupported claims

- The prior progress document's reported 538 Cloudflare and 135 Figma rows, original test counts and student workflows are supported. The live browser test checks HTTPS and source links in the UI. It does not open the employer application page or validate 673 URLs.
- The showcase renders synthetic snapshots. The claim that the showcase opens working screens holds for linked workflows. Any claim that all 11 preview panels themselves execute production actions, or use verified employer data, would be unsupported.
- The architecture references seven repos. Greenhouse and PyCasbin run in the baseline, and OpenATS UI primitives were adapted. JobSpy vocabulary, Novu inbox patterns and DeepInterview workflow ideas are present. Live JobSpy scraping, a Novu service and DeepInterview voice integration are absent. The optional Docling path was unverified. [Current third-party attributions](THIRD_PARTY_ATTRIBUTIONS.md)
- Baseline career recommendations, structured resume fields, matching, roadmap tasks, default resume coaching and interview feedback run in Python. Only optional coaching invokes an external LLM. Live successful inference was unverified.

### G. Data source audit

| Actual source | Imported | Exact publisher URL matches | Stored links used as apply links | Direct application pages confirmed | Deadlines | Canonical duplicates | Page unverified |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cloudflare public Greenhouse board | 538 | 538 | 538 | 296 | 0 | 0 | 242 |
| Figma public Greenhouse board | 135 | 135 | 135 | 135 | 0 | 0 | 0 |
| **Total** | **673** | **673** | **673** | **431** | **0** | **0** | **242** |

- Requeried both boards and compared every stored external ID and exact URL. All 673 matched. Four separate synthetic jobs were excluded. [Cloudflare feed](https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs) · [Figma feed](https://boards-api.greenhouse.io/v1/boards/figma/jobs)
- Requested every original application URL and followed redirects. A verified page returned HTTP 200, retained the exact job ID in the final URL and contained a recognisable apply control. Retried transient or blocked responses. The unresolved set included 199 HTTP 403 responses and 43 request failures. No expiry was confirmed from those failures.
- All 673 original rows had descriptions, stored publication dates, feed observation timestamps and active catalogue status. The original data reported 16 internships, 81 salary fields, 407 work arrangement fields, 81 rows with required skills and 100 with preferred skills. Zero rows held structured graduation year eligibility or a deadline.
- Source provenance is strong for these two boards. Individual apply-page accessibility was confirmed for 431 and remains unknown for 242. The original schema has a single URL so it cannot distinguish a job detail URL from a separate apply URL.

### H. Security and privacy problems

- The baseline account routes, profile and downloads use cookie authentication. Two-account tests confirmed private resume ownership and reminder isolation. The default local HTTP cookie configuration requires switching to HTTPS and secure cookies for deployment.
- The student scope has no organisation or recruiter role model. There is no consent layer for future sharing and no granted access to audit. Owner checks cover existing private records.
- The audit table records some successful changes. Reads, access denials, failed logins and consent decisions are missing from the audit trail. Process-local rate limits do not coordinate across app instances.
- The global catalogue refresh is available to any signed-in personal student, guarded by a process-local limit. Demo entry and the synthetic showcase are publicly available when demo mode is enabled. Private SQLite data and backups depend on host permissions.
- Optional OpenAI-compatible coaching sends text to an operator-configured destination with per-request opt-in. No successful external call was available to validate production deployment.

### I. Priority list

- **P0 · Hackathon demonstration** — Chat-first entry, key testing and clear failure states, resume or manual profile setup, a working live search, fixed chat input, source-linked apply button and honest eligibility wording.
- **P1 · Important improvements** — Structured input and wider listing coverage, stronger application-page verification, source-backed interview practice, student evidence and separate interview reminders. If the recruiter problem is in scope, develop employer roles, publishing and consent together.
- **P2 · Optional future features** — More job providers, external reminder delivery, employer analytics and employer-facing interview scheduling.

### J. Final verdict

1. **Student portal** — Yes. The core account, private profile, job search, plan and tracker worked.
2. **Job discovery** — Yes, for configured public Greenhouse boards. Coverage and filters were limited.
3. **Imported opportunities** — All 673 matched original employer feeds. I directly confirmed 431 application pages.
4. **Resume extraction** — Yes for DOCX and readable PDFs. The original field parser was heuristic.
5. **Personalised career guidance** — Partly. It ranked a fixed catalogue with profile signals. It lacked free-form counselling.
6. **Skill-gap analysis** — Yes for known listing fields. The app could not independently validate a student's skill.
7. **Preparation plans** — Yes. Local generation and persistent progress worked.
8. **Recruiter portal** — No. There were no company or recruiter accounts, routes or screens.
9. **Student-company consent** — No. Student data is private in the student-only system.
10. **Remaining work at the checkpoint** — 43 partially completed rows, 47 absent rows and 3 unverified rows. The checklist states the specific work for each. The counts describe audit items and cannot estimate engineering time.
