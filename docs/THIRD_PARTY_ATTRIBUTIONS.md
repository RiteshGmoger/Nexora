# Third-party attributions

Nexora runs from this repository. None of the seven sibling clones is imported by path or needed for startup. The clones are outside the Nexora directory and were left in place. Published package licences and notices remain part of each installed dependency.

| Reference | What it provides | Nexora contribution | Runtime and licence |
|---|---|---|---|
| Freehire | Job ingestion and employer board integrations | Public Greenhouse board contract and ingestion approach in `app/services/sources.py` | The full clone is unnecessary. Keep the [MIT licence](Freehire-LICENSE.txt). |
| OpenATS | Recruiting application and UI primitives | Adapted shadcn/Base UI Button, Input, Badge, Card, Tabs, dropdown menu, and class helpers in `frontend/src/components/ui/` and `frontend/src/lib/utils.ts` | The full clone is unnecessary. Retain attribution and the [Apache 2.0 licence](OpenATS-LICENSE.txt). |
| Docling | Local document conversion with layout extraction | Optional converter in `app/services/docling_worker.py` and `app/services/resumes.py` | Poppler and DOCX XML cover the default setup. Optional Docling is an installed MIT package. |
| DeepInterview | Interview and assessment workflows | Design reference for `app/services/coaching.py`. Adapted project and coding questions from `skills/generic-software-engineer-intern.md` at commit `bd6d136` in `app/services/practice.py` | The source pack is hand-curated practice. Keep the [Apache 2.0 licence](DeepInterview-LICENSE.txt) and [notice](DeepInterview-NOTICE.txt). |
| JobSpy | Job aggregation and employment categories | Adapted employment labels in `app/services/sources.py` | The full clone and scrapers are unnecessary. Keep the [MIT licence](JobSpy-LICENSE.txt). |
| PyCasbin | Permission policy evaluation | Installed `pycasbin` and ownership rules in `app/security.py` | The package is required. Preserve its Apache 2.0 licence in distributions. The full clone is unnecessary. |
| Novu | Notification delivery and inbox | Inbox and acknowledgement patterns in `app/services/reminders.py` and `frontend/src/components/reminder-inbox.tsx` | Nexora implements its own inbox. Novu's open-source portions carry an MIT licence. The clone and service are unnecessary. |

Roamies served as a model-routing reference. Nexora uses HTTP and the official Claude Agent SDK in a text-only server helper for the Roamies-style route. No Roamies source code or credentials are included. [AgentRouter public setup](https://agentrouter.org/docs/pi.html)
