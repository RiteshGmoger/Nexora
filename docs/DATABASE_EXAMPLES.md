# Database examples

The local template seed uses synthetic identities and companies. Generated IDs and relative dates vary across databases.

| Table | Example |
| --- | --- |
| `users` | Arjun Vale · `arjun@demo.nexora.invalid` · demo template |
| `profiles` | Arjun’s B.Tech profile · 2027 graduation · software engineering · Python evidence from a campus route planner |
| `resumes` | `Arjun-Vale.docx` · version 1 · confirmed · document and structured extraction |
| `sources` | `synthetic` · Nexora synthetic examples |
| `opportunities` | `orbit-swe` · Orbit Labs · Software Engineering Intern · remote |
| `assessments` | Arjun and `orbit-swe` · listed requirements met · 86% skill compatibility |
| `roadmaps` | Arjun · software engineering · four weeks · 35 minutes per weekday |
| `tasks` | Practice Data structures · Princeton Algorithms resource · saved practice notes |
| `applications` | Orbit Labs · Preparing · document checklist and a due follow-up |
| `application_events` | Orbit Labs application moved from Saved to Preparing |
| `interviews` | DSA practice · duplicate-detection answer · concept feedback |
| `audit` | Resume version 1 confirmed by its owner |
| `sessions` | Created dynamically on login from an opaque cookie. The database stores its digest and expiry. |

You can enter a demo without credentials via `/demo`. During local development only, the persona email addresses use the `@demo.nexora.invalid` domain and the seed password is `Nexora-local-demo-2026`. The database stores a password hash. Demo sign-ins create fresh private workspaces.
