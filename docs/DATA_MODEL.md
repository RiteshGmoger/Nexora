# Data model

SQLAlchemy defines the canonical schema in `app/db/models.py`. The default database is SQLite. Alembic revisions can upgrade an existing database in place. Timestamps are stored as UTC and dates supplied by a source or student are stored as ISO calendar dates.

| Model and table | Main fields and feature | Keys and indexes |
| --- | --- | --- |
| User · `users` | Name, email, password hash, demo/template flags, creation timestamp. Account and demo isolation. | UUID primary key. Unique email, index on demo. |
| SessionToken · `sessions` | Digest and expiry for one browser session. | Digest primary key, indexed user FK and expiry. |
| Profile · `profiles` | Confirmed profile JSON, onboarding flag. Education, career goals, interests, location and employment preferences, projects, skills and their evidence, experience, certifications and links. | User FK and primary key. One per account. |
| Resume · `resumes` | Filename, document kind, SHA-256, version, private bytes, extraction JSON, review/failure state and error. | UUID primary key, indexed user FK. Unique user plus hash, and user plus version. |
| Source · `sources` | Feed label, original URL, demo flag, last attempt, last success and error. | Text primary key such as `greenhouse:figma`. |
| Opportunity · `opportunities` | External ID, URL and normalized URL key, company, title, structured requirements, original description, category, employment, workplace, location, pay, publication date, deadline, verification and listing status. | String primary key, indexed source FK, URL key and status. Unique source plus external ID, and source plus URL key. |
| Assessment · `assessments` | Latest result for an opportunity, including eligibility checks, compatibility, skill evidence and supporting reasons. | UUID primary key, indexed user and opportunity FKs. Unique user plus opportunity. |
| Roadmap · `roadmaps` | Target role, optional opportunity ID, days, weeks, minutes per weekday, learning style, modification time. | UUID primary key, indexed user FK. The opportunity ID is an application-level link. |
| Task · `tasks` | Weekly milestone, stable task key, title, instructions, estimated minutes, optional resource link and skill-check prompt, completion and notes. | UUID primary key, indexed roadmap FK. Unique roadmap plus task key. |
| Application · `applications` | Opportunity, stage, notes, checklist, application date, follow-up, assessment and interview dates, links, and persisted acknowledgement of the current reminder. Saved opportunities are applications at the Saved stage. | UUID primary key, indexed user and opportunity FKs. Unique user plus opportunity. |
| ApplicationEvent · `application_events` | Stage and change timestamp. | UUID primary key, indexed application FK. |
| Interview · `interviews` | Practice topic, questions, submitted text answers and feedback. | UUID primary key, indexed user FK. |
| ChatThread · `chat_threads` | Title, transcript and job-search context, selected job, pending changes and an update revision. | UUID primary key, indexed owner. Migration 0006 preserved the old chat as a separate thread. |
| Audit · `audit` | Action, structured metadata and timestamp for major account, resume, roadmap, matching and coaching events. | UUID primary key, indexed user FK. |

Private rows cascade on account deletion. Application events and roadmap tasks cascade through their parents. Opportunities reference their source, and application and assessment rows reference their opportunity. Source refreshes update status rather than removing historical opportunities. In-app reminders derive from the application’s dates and optionally the opportunity deadline. Career recommendations derive from the confirmed profile and the local role catalogue.
