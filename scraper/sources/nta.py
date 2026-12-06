"""Parser for the National Testing Agency (nta.ac.in): JEE, NEET, CUET, etc.

The home page has a "latest" box listing notices newest first.
Each item looks like:
    <p><content>Title text</content><a href="/Download/Notice/Notice_20261205124428.pdf">Read More</a></p>
The date and time are part of the file name (Notice_YYYYMMDDhhmmss).
If NTA changes its layout, only this file needs fixing.
"""
import re
from datetime import date
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from common import get, make_id

SOURCE = "nta.ac.in"
CATEGORY = "Entrance Exams"
PAGE = "https://nta.ac.in/"

# Notices meant for staff/vendors, not students.
SKIP_WORDS = ("empanelment", "tender", "invigilator", "city coordinator")

DATE_IN_NAME = re.compile(r"Notice_(\d{4})(\d{2})(\d{2})\d*", re.IGNORECASE)


def fetch(since: date, known: frozenset = frozenset()) -> list[dict]:
    html = get(PAGE).text
    soup = BeautifulSoup(html, "html.parser")
    box = soup.select_one("div.box-part-home-latest")
    if box is None:
        raise ValueError("NTA layout changed: latest-notices box not found")

    items = []
    for p in box.find_all("p"):
        link_tag = p.find("a", href=True)
        title_tag = p.find("content")
        if not link_tag or not title_tag:
            continue
        title = " ".join(title_tag.get_text(" ", strip=True).split())
        link = urljoin(PAGE, link_tag["href"])
        m = DATE_IN_NAME.search(link)
        if not title or not m:
            continue  # no date we can trust, skip
        posted = date(int(m[1]), int(m[2]), int(m[3]))
        if posted < since:
            break  # list is newest first; the rest is older
        if any(w in title.lower() for w in SKIP_WORDS):
            continue
        items.append({
            "id": make_id(SOURCE, link),
            "category": CATEGORY,
            "title": title,
            "posted_date": posted.isoformat(),
            "source": SOURCE,
            "link": link,
        })
    return items
