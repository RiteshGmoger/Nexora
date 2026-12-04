"""Build a private inbox from due dates already stored on applications."""
import hashlib

from app.dates import ist_today


def due_reminder(application, opportunity):
    if application.status in {"Offer", "Rejected", "Withdrawn"}:
        return None
    today = ist_today().isoformat()
    dates = {
        "Follow-up": application.reminder_on,
        "Assessment": application.assessment_on,
        "Interview": application.interview_on,
        "Application deadline": opportunity.deadline if application.status in {"Saved", "Preparing"} else None,
    }
    due = [(label, day) for label, day in dates.items() if day and day <= today]
    if not due:
        return None
    key = hashlib.sha256(repr((application.status, due)).encode()).hexdigest()
    return {
        "id": application.id,
        "opportunity_id": opportunity.id,
        "title": opportunity.title,
        "company": opportunity.company,
        "due_on": min(day for _, day in due),
        "reasons": [label for label, _ in due],
        "read": application.reminder_read_key == key,
        "key": key,
    }
