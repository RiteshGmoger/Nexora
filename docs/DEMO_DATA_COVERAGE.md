# Demo data coverage

`.venv/bin/python -m app.db.seed_demo` verifies every application table against the synthetic templates and linked records. The migration test runs the seed twice and checks that the results match and a pre-existing account survives the upgrade.

| Table | Seeded templates and rows | Relationship |
| --- | ---: | --- |
| Users | 5 | Software engineering, beginner, exploring, quantitative development, incomplete profile |
| Profiles | 5 | One for each synthetic template |
| Resumes | 1 | Owned by Arjun |
| Sources | 1 | Synthetic catalogue |
| Opportunities | 4 | Members of the synthetic catalogue |
| Assessments | 1 | Arjun and the Orbit Labs internship |
| Roadmaps | 1 | Owned by Arjun |
| Tasks | 3 | Linked to Arjun’s roadmap |
| Applications | 3 | Arjun and three synthetic opportunities |
| Application events | 5 | Linked to the seeded applications |
| Interviews | 1 | Arjun’s DSA practice session and feedback |
| Audit | 1 | Arjun’s resume confirmation |
| Sessions | Created on sign-in | Browser tests and API tests exercise isolated account sessions |

The Orbit Labs application supplies a due reminder when an Arjun demo workspace is opened. Other personas make the empty, no-resume, and incomplete-profile paths available.
