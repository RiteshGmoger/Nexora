# Decisions

- Center the first release on the student journey and use a single application shell.
- Use immutable rubric-based matching logic for core assessments and separate eligibility from weighted skill evidence.
- Keep resume review and confirmed profile fields separate. Store document versions privately in the canonical database.
- Use a local fallback for every coaching flow. Optional external AI only receives text the user submits for that request.
- Use synthetic source records for the demo and keep public-source results traceable to the original employer URLs.
- Use the existing app as the continuation point in `~/Downloads/Nexora`. Upgrade stored student data in place with a nullable reminder acknowledgement field.
- Keep upstream delivery, scraper and video stacks optional. Student reminders derive from dates already recorded on applications, and employment labels normalize only supported source values.
