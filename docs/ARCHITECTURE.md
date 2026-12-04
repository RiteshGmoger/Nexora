# Architecture

Vite/React uses one same-origin REST API. FastAPI validates input and uses SQL scopes and a PyCasbin policy for private records. SQLAlchemy uses one SQLite database with Alembic revisions and a configurable driver URL. Profiles, resume versions, catalogue sources and opportunities, assessments, and progress records have separate lifecycle boundaries.

The public site leads with a student workspace preview. Navigation connects Overview, Profile and Resume, Career discovery, Opportunities, Skill gaps, Roadmap, Applications and Interview practice. Overview prioritizes the next action. Opportunities use a searchable list and a detail view with source and evidence. Small viewports switch the app rail to a responsive menu and stack content. Load, error, empty and disabled states accompany API-driven actions.

```text
Browser routes
  PublicLayout → Landing → ProductPreview → Workflow
  PublicLayout → Showcase → StageSelector → DemoRouteLink
  PublicLayout → Auth / DemoPersonas
  WorkspaceLayout → Sidebar / Topbar → ReminderInbox / FeaturePage
    Overview → NextAction → ProgressSummary → OpportunityRows
    Profile → ProfileForm / ResumePanel → ReviewDraft
    Opportunities → Filters → JobList → JobDetail → MatchEvidence
    Career / Gaps / Roadmap / Applications / Practice
```

| Design risk | Design response |
|---|---|
| Low-contrast glass | Frosted navigation over dark surfaces and opaque reading panels |
| Noisy animation | Short press and entrance effects, reduced-motion support |
| Generic metrics | Display only API-backed counts and specific next actions |
| Unclear demo boundaries | Label synthetic records and create an isolated writable demo account |
| Mobile overload | Stack forms, wrap filters and collapse the navigation rail |
