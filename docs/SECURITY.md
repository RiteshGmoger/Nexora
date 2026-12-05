# Privacy and security

- Sessions use random opaque tokens with SHA-256 digests at rest, a seven-day expiry, and HttpOnly SameSite=Lax cookies. Passwords use salted scrypt. Authentication attempts are rate limited per client in the running process.
- Configure the exact frontend origin in `NEXORA_PUBLIC_ORIGIN` and enable `NEXORA_COOKIE_SECURE=true` for an HTTPS deployment. Mutating browser requests from other origins are rejected. API responses use `Cache-Control: no-store`.
- Owner-scoped queries protect collections. PyCasbin enforces ownership on private resources loaded by ID, including chat history, documents, study plans, practice answers and reminder acknowledgement.
- Resume files are stored within the private database. Downloads require the owner's session. Bounded input, page limits, subprocess timeouts and DOCX archive checks limit resource use. Confirmed profile data changes only on a student save or confirmation.
- The application UI displays supported employer URLs and uploaded text as text. Operators control the Greenhouse board allowlist. The connector uses HTTPS, a bounded response size and timeouts. Repeated or failed fetches preserve previously imported records.
- Demo templates use synthetic accounts. Demo entry creates a writable disposable workspace and marks synthetic listings. Real users receive published listings. The student release has no recruiter access.
- External coaching uses the submitted excerpt and target after opt-in. When a student chooses their connected key, it also uses relevant confirmed profile fields. Setup discloses when the chosen provider receives resume text. Coaching output is presented as a draft. The audit stores provider and usage metadata when available. Matching, application status and authorization run independently of coaching output.
- Settings offers a JSON export and account deletion. Original documents can be downloaded from resume history. Deleting an account cascades to its private rows and leaves public opportunities available.

The local SQLite database uses operating-system file permissions. HTTP development, process-local rate limits and the current backup setup are intended for local use. An external deployment needs HTTPS, protected database backups and deployment-level rate limiting.
