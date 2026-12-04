from datetime import datetime
from zoneinfo import ZoneInfo


def ist_today():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()
