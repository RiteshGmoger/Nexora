# Entity relationships

```mermaid
erDiagram
    USERS ||--|| PROFILES : confirms
    USERS ||--o{ SESSIONS : signs_in
    USERS ||--o{ RESUMES : uploads
    USERS ||--o{ ASSESSMENTS : compares
    USERS ||--o{ ROADMAPS : plans
    USERS ||--o{ APPLICATIONS : tracks
    USERS ||--o{ INTERVIEWS : practises
    USERS ||--o{ AUDIT : generates
    SOURCES ||--o{ OPPORTUNITIES : publishes
    OPPORTUNITIES ||--o{ ASSESSMENTS : evaluated_in
    OPPORTUNITIES ||--o{ APPLICATIONS : tracked_in
    ROADMAPS ||--o{ TASKS : contains
    APPLICATIONS ||--o{ APPLICATION_EVENTS : changes_stage
```

Each profile uses the owner's user ID as its primary key. JSON fields keep a confirmed profile, a draft extraction, eligibility evidence, question and answer history, and per-task resource information together with their parent records.
