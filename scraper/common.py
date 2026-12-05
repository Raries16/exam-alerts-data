"""Shared helpers used by every site parser."""
import hashlib
import time
import urllib.robotparser
from urllib.parse import urlparse

import requests

# We always identify ourselves honestly. Never pretend to be a browser.
USER_AGENT = "ExamAlertsBot/1.0 (+https://github.com/Raries16/exam-alerts-data)"
TIMEOUT = 30  # seconds per request
PAUSE = 3  # seconds between requests to the same site (polite rate)

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT

_robots_cache: dict[str, urllib.robotparser.RobotFileParser] = {}
_robots_note: dict[str, str] = {}  # why a site is off-limits, for the log


def allowed_by_robots(url: str) -> bool:
    """True if the site's robots.txt lets our bot read this URL.
    A missing robots.txt (404) means everything is allowed.
    If robots.txt itself is blocked (401/403), we treat the site as off-limits."""
    parts = urlparse(url)
    root = f"{parts.scheme}://{parts.netloc}"
    if root not in _robots_cache:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = session.get(root + "/robots.txt", timeout=TIMEOUT)
            if r.status_code in (401, 403):
                rp.disallow_all = True
                _robots_note[root] = f"robots.txt returned HTTP {r.status_code} (site blocks us)"
            elif r.status_code >= 400:
                rp.allow_all = True
            else:
                rp.parse(r.text.splitlines())
        except requests.RequestException as e:
            rp.disallow_all = True  # can't check, so don't scrape
            _robots_note[root] = f"could not reach robots.txt ({type(e).__name__})"
        rp.modified()  # mark as checked; otherwise can_fetch() always says no
        _robots_cache[root] = rp
    return _robots_cache[root].can_fetch(USER_AGENT, url)


def robots_note(url: str) -> str:
    parts = urlparse(url)
    return _robots_note.get(f"{parts.scheme}://{parts.netloc}", "robots.txt rules")


def get(url: str) -> requests.Response:
    """Polite GET: checks robots.txt, waits between requests, raises on errors."""
    if not allowed_by_robots(url):
        raise PermissionError(f"not allowed: {robots_note(url)} for {url}")
    time.sleep(PAUSE)
    r = session.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return r


def make_id(source: str, link: str) -> str:
    """Stable unique id: a short hash of source + link."""
    return hashlib.sha1(f"{source}|{link}".encode()).hexdigest()[:16]
