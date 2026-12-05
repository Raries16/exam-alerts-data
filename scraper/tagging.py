"""Adds labels to each notification: type, badge, group, org, exam, state.

Labels are worked out from the title with simple keyword rules, so a few
items may be mislabelled. To fix one by hand, add it to fixes.json:
    {"<id>": {"type": "Result", "exam": "SSC CGL"}}
Hand fixes always win over the rules.
"""
import json
import re
from pathlib import Path

from catalog import EXAMS, ORGS

FIXES_FILE = Path(__file__).parent / "fixes.json"

# (type, regex). Checked top to bottom: the first match wins.
TYPE_RULES = [
    ("Answer Key", r"answer key"),
    ("Result", r"\bresults?\b|scores? of|\bmarks\b|cut ?off|\brank\b|merit list"
               r"|allotment under|shortlist|selected candidates"),
    ("Admit Card", r"admit card|call letter|admission certificate|city intimation"
                   r"|intimation of examination city|city slip|examination city"),
    ("Jobs", r"inviting (online )?application|notification for recruitment"
             r"|^recruitment of|vacancy notification|^notice of .*exam"
             r"|registration portal|application portal|extension of .*(date|registration)"
             r"|engagement of|apply online"),
    ("Exam Date", r"schedul|exam(ination)? date|\bdates? (of|for) |announcement of date|calend[ae]r|revised dates"),
]
BADGES = [
    ("Form re-opened", r"re-?open"),
    ("Date extended", r"extension|extended"),
]


def _load_fixes() -> dict:
    if FIXES_FILE.exists():
        return json.loads(FIXES_FILE.read_text())
    return {}


def classify_type(title: str) -> str:
    t = title.lower()
    for name, rx in TYPE_RULES:
        if re.search(rx, t):
            return name
    return "Notice"


def find_exam(title: str, source: str):
    for name, rx, group, only in EXAMS:
        if only and only != source:
            continue
        if re.search(rx, title, re.IGNORECASE):
            return name, group
    return None, None


def tag(item: dict, fixes: dict) -> dict:
    title, source = item["title"], item["source"]
    org, default_group, state = ORGS.get(source, (source, "Central Govt Jobs", "All India"))
    kind = classify_type(title)
    exam, group = find_exam(title, source)

    out = dict(item)
    out.update({
        "type": kind,
        "org": org,
        "group": group or default_group,
        "state": state,
    })
    out.pop("exam", None)
    out.pop("badge", None)
    if exam:
        out["exam"] = exam
    if kind == "Jobs":
        for badge, rx in BADGES:
            if re.search(rx, title, re.IGNORECASE):
                out["badge"] = badge
                break
    out.update(fixes.get(item["id"], {}))
    out["category"] = out["group"]  # kept so older app versions still work
    return out


def tag_all(items: list[dict]) -> list[dict]:
    fixes = _load_fixes()
    return [tag(n, fixes) for n in items]
