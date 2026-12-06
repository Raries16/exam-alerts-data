"""Parser for the Staff Selection Commission (ssc.gov.in).

The SSC website loads its notice board from a JSON API. We call the same API
with the same parameters the website itself uses, newest first.
Each notice has a headline, a createdAt timestamp and a PDF attachment.
If SSC changes its API, only this file needs fixing.
"""
from datetime import date, datetime, timedelta, timezone

from common import get, make_id

SOURCE = "ssc.gov.in"
CATEGORY = "SSC"
API = "https://ssc.gov.in/api/general-website/portal/notice-boards"
FILE_BASE = "https://ssc.gov.in/api/attachment/"
PAGE_SIZE = 10  # the API returns at most 10 per page
MAX_PAGES = 15  # at most 150 notices per run
IST = timezone(timedelta(hours=5, minutes=30))


def _query(page: int) -> str:
    params = {
        "page": page, "limit": PAGE_SIZE, "contentType": "notice-boards",
        "key": "createdAt", "order": "DESC", "isAttachment": "true",
        "language": "english",
        "attributes": "id,headline,examId,contentType,redirectUrl,startDate,endDate,language,createdAt",
    }
    return API + "?" + "&".join(f"{k}={v}" for k, v in params.items())


def fetch(since: date, known: frozenset = frozenset()) -> list[dict]:
    """known = ids we already have; once a whole page is known we stop,
    so a normal 30-minute run needs only one request."""
    items = []
    for page in range(1, MAX_PAGES + 1):
        data = get(_query(page)).json()
        if data.get("statusCode") != "200":
            raise ValueError(f"SSC API error: {data.get('statusMessage')}")
        rows = data.get("data") or []
        for row in rows:
            created = datetime.fromisoformat(row["createdAt"].replace("Z", "+00:00"))
            posted = created.astimezone(IST).date()
            if posted < since:
                return items  # newest first; the rest is older
            title = " ".join((row.get("headline") or "").split())
            link = _link(row)
            if not title or not link:
                continue
            items.append({
                "id": make_id(SOURCE, link),
                "category": CATEGORY,
                "title": title,
                "posted_date": posted.isoformat(),
                "source": SOURCE,
                "link": link,
            })
        if not rows:
            break
        if all(make_id(SOURCE, _link(r) or "") in known for r in rows):
            break  # nothing new on this page, so nothing new after it
    return items


def _link(row: dict) -> str | None:
    """Prefer the PDF attachment; fall back to the redirect URL."""
    for att in row.get("attachments") or []:
        path = (att.get("path") or "").replace("\\", "/")
        if path:
            return FILE_BASE + path
    url = row.get("redirectUrl") or ""
    return url if url.startswith("https://") else None
