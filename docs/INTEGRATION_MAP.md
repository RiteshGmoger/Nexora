# Integration map

Nexora is the application that brings the seven references together. Vite serves the original Nexora interface, FastAPI serves its API, and SQLAlchemy persists data in the same database.

| Repository | Contribution | Where it runs |
| --- | --- | --- |
| Freehire | Public Greenhouse board contract and ingestion approach | `app/services/sources.py` |
| OpenATS | Adapted shadcn/Base UI Button, Card, Input, Badge and Tabs plus class merge utility | `frontend/src/components/ui/` and `frontend/src/lib/` |
| Docling | Optional local `DocumentConverter` adapter. Poppler and a local DOCX parser cover the default setup. | `app/services/docling_worker.py` and `resumes.py` |
| DeepInterview | Session, assessment and feedback design adapted to a local text interview | `app/services/coaching.py` and interview API |
| JobSpy | Standard employment vocabulary used for public feed normalization and search filters | `app/services/sources.py` and opportunities page |
| PyCasbin | Installed policy engine and attribute-based ownership rules | `app/security.py` and private-resource API routes |
| Novu | In-app read/unread and acknowledgement pattern, backed by Nexora application dates | `app/services/reminders.py` and the workspace reminder inbox |

The JobSpy reuse is its vocabulary. The Novu reuse is its inbox pattern. Live JobSpy scrapers, a Novu delivery backend, and DeepInterview voice services require separate upstream configuration and are outside the local student release.
