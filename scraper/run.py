"""Scheduled job (every 30 minutes): read every source, add new items to notifications.json.

Run from the repo root:  python scraper/run.py
- One parser per site (scraper/sources/*.py). A failing site is logged and
  skipped; the others still update.
- Existing items are never overwritten (their first-seen data is kept).
- Items older than KEEP_DAYS are dropped to keep the file small.
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sources import ibps, nta, ssc  # add new site parsers here
from tagging import tag_all

SOURCES = [nta, ssc, ibps]
KEEP_DAYS = 90
OUT = Path(__file__).parent.parent / "notifications.json"
IST = timezone(timedelta(hours=5, minutes=30))


def main() -> int:
    today = datetime.now(IST).date()
    since = today - timedelta(days=KEEP_DAYS)

    old = {}
    if OUT.exists():
        data = json.loads(OUT.read_text())
        old = {n["id"]: n for n in data.get("notifications", [])}

    merged = dict(old)
    new_items, status = [], []
    for src in SOURCES:
        try:
            found = src.fetch(since, frozenset(merged))
            added = [n for n in found if n["id"] not in merged]
            for n in added:
                merged[n["id"]] = n
            new_items += added
            status.append({"source": src.SOURCE, "ok": True,
                           "found": len(found), "new": len(added)})
            print(f"OK   {src.SOURCE}: {len(found)} found, {len(added)} new")
        except Exception as e:  # one site failing must not stop the others
            status.append({"source": src.SOURCE, "ok": False, "error": str(e)[:200]})
            print(f"FAIL {src.SOURCE}: {e}")

    keep = [n for n in merged.values()
            if date.fromisoformat(n["posted_date"]) >= since]
    # Labels (type, group, exam...) are worked out again every run, so
    # improved rules and hand fixes also apply to older items.
    keep = tag_all(keep)
    keep.sort(key=lambda n: (n["posted_date"], n["id"]), reverse=True)

    # Only save when the notifications really changed, so a run that finds
    # nothing new doesn't create a new version of the file every 30 minutes.
    old_list = json.loads(OUT.read_text()).get("notifications") if OUT.exists() else None
    if keep == old_list:
        print("No changes; file left as it is.")
    else:
        OUT.write_text(json.dumps({
            "is_sample": False,
            "schema": 2,
            "generated_at": datetime.now(IST).isoformat(timespec="seconds"),
            "sources": status,
            "notifications": keep,
        }, indent=2, ensure_ascii=False) + "\n")
        print(f"Saved {len(keep)} items ({len(new_items)} new) to {OUT.name}")

    # Phase 3 will send push alerts for new_items here.
    # Fail the run only if every source failed, so GitHub shows a red mark.
    return 0 if any(s["ok"] for s in status) else 1


if __name__ == "__main__":
    sys.exit(main())
