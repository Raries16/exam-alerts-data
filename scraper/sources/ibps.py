"""Parser for IBPS (ibps.in): bank PO, clerk and specialist officer exams.

The "CRP updates" page lists links whose text starts with a date, e.g.
    <a href="...pdf">03 Dec 26 Interview Call Letter for CRP-PO/MTs-XVI</a>
If IBPS changes its layout, only this file needs fixing.
"""
import re
from datetime import date, datetime

from bs4 import BeautifulSoup

from common import get, make_id

SOURCE = "ibps.in"
CATEGORY = "Banking"
PAGE = "https://www.ibps.in/index.php/crp-updates/"

# "03 Dec 26 Title text"
DATED = re.compile(r"^(\d{1,2} [A-Za-z]{3} \d{2})\s+(.+)$")


def fetch(since: date, known: frozenset = frozenset()) -> list[dict]:
    soup = BeautifulSoup(get(PAGE).text, "html.parser")
    items, seen_any = [], False
    for a in soup.find_all("a", href=True):
        text = " ".join(a.get_text(" ", strip=True).split())
        m = DATED.match(text)
        if not m or not a["href"].startswith("http"):
            continue
        seen_any = True
        try:
            posted = datetime.strptime(m[1], "%d %b %y").date()
        except ValueError:
            continue
        if posted < since:
            continue
        link = a["href"].replace("http://", "https://", 1)
        items.append({
            "id": make_id(SOURCE, link),
            "category": CATEGORY,
            "title": m[2],
            "posted_date": posted.isoformat(),
            "source": SOURCE,
            "link": link,
        })
    if not seen_any:
        raise ValueError("IBPS layout changed: no dated links found")
    return items
