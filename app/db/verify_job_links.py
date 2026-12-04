"""Verify known application links. Add --save to record the result alongside feed timestamps."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.db.engine import make_engine
from app.db.models import Opportunity, Source, now
from app.services.link_checks import check


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", help="Limit to an exact source ID. Repeat to include more.")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    engine = make_engine(Settings().database_url)
    with Session(engine) as db:
        query = select(Opportunity).join(Source).where(Source.demo.is_(False))
        if args.source:
            query = query.where(Source.id.in_(args.source))
        rows = [(row.id, row.source_id, row.apply_url or row.url) for row in db.scalars(query) if row.apply_url or row.url]
    checked = Counter()
    stamp = now()
    timeout = httpx.Timeout(8, connect=5)
    with httpx.Client(timeout=timeout, headers={"User-Agent": "Mozilla/5.0 (compatible; NexoraJobLinkCheck/1.0)"}) as client, ThreadPoolExecutor(max_workers=10) as pool, Session(engine) as db:
        for (key, source_id, url), (status, code) in zip(rows, pool.map(lambda item: check(item[2], client), rows)):
            checked[source_id, status, code] += 1
            if args.save:
                row = db.get(Opportunity, key)
                if row and (row.apply_url or row.url) == url:
                    row.link_status, row.link_checked_at = status, stamp
                if sum(checked.values()) % 30 == 0:
                    db.commit()
        if args.save:
            db.commit()
    print(f"Checked {len(rows)} URLs at {stamp.isoformat()}Z")
    for item, total in sorted(checked.items(), key=lambda pair: str(pair[0])):
        print(*item, total)


if __name__ == "__main__":
    run()
