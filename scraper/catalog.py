"""The lists the scraper uses to label each notification.

- ORGS: one entry per source website (organisation, default group, state).
- EXAMS: known exams, matched against the title (first match wins, so put
  more specific patterns first). The exam decides the group, because one
  organisation can run exams in different groups (NTA runs NET, CMAT, JEE...).
- GROUPS: the fixed list of groups the app shows, in display order.

To add an exam: add one line to EXAMS. Nothing else needs changing.
"""

GROUPS = [
    "Central Govt Jobs", "Banking", "Defence", "Railways",
    "Teaching & Research", "Engineering & Medical Entrance", "Management",
    "Law & Judiciary", "PSU", "State Exams",
]

# source website -> (organisation, group used when no exam matches, state)
ORGS = {
    "nta.ac.in": ("NTA", "Engineering & Medical Entrance", "All India"),
    "ssc.gov.in": ("SSC", "Central Govt Jobs", "All India"),
    "ibps.in": ("IBPS", "Banking", "All India"),
}

# (exam name shown in the app, regex on the title, group, only for this source or None)
EXAMS = [
    # --- NTA ---
    ("CSIR-UGC NET", r"CSIR", "Teaching & Research", "nta.ac.in"),
    ("UGC-NET", r"UGC[- ]?NET", "Teaching & Research", "nta.ac.in"),
    ("JEE Main", r"\bJEE\b|Joint Entrance Exam", "Engineering & Medical Entrance", "nta.ac.in"),
    ("NEET", r"\bNEET\b", "Engineering & Medical Entrance", "nta.ac.in"),
    ("CUET", r"\bCUET\b", "Engineering & Medical Entrance", "nta.ac.in"),
    ("AIAPGET", r"AIAPGET|Ayush Post Graduate", "Engineering & Medical Entrance", "nta.ac.in"),
    ("NIFT Entrance", r"NIFTEE|Fashion Technology", "Engineering & Medical Entrance", "nta.ac.in"),
    ("CMAT", r"\bCMAT\b|Common Management Admission", "Management", "nta.ac.in"),
    ("Sainik School (AISSEE)", r"AISSEE|Sainik School", "Defence", "nta.ac.in"),
    ("RIMC Entrance", r"RIMC", "Defence", "nta.ac.in"),
    ("Military School (RMS CET)", r"RMS|Rashtriya Military School", "Defence", "nta.ac.in"),
    ("Army Cadet College", r"Army Cadet College", "Defence", "nta.ac.in"),
    ("SWAYAM", r"SWAYAM", "Teaching & Research", "nta.ac.in"),
    ("NITTT", r"NITTT|Technical Teachers Training", "Teaching & Research", "nta.ac.in"),
    ("SHRESHTA", r"SHRESHTA", "Teaching & Research", "nta.ac.in"),
    ("NTA Recruitment", r"Vacancy Notification|Engagement of|posts in (the )?N(TA|ational Testing)", "Central Govt Jobs", "nta.ac.in"),
    # --- SSC ---
    ("SSC Departmental Exams", r"Departmental|CGEPT|Coast Guard|CAG - SAS", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC CGL", r"Combined Graduate Level", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC CHSL", r"Combined Higher Secondary", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC MTS", r"Multi[- ]?Tasking", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC GD Constable", r"Constable \(GD\)|Constable GD", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC CPO (SI)", r"Sub[- ]?Inspector|\bSI in D", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC JE", r"Junior Engineer", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC Stenographer", r"Stenographer", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC Hindi Translator", r"Hindi Translator", "Central Govt Jobs", "ssc.gov.in"),
    ("SSC Selection Posts", r"Selection Post", "Central Govt Jobs", "ssc.gov.in"),
    # --- IBPS ---
    ("IBPS RRB", r"RRBs?\b", "Banking", "ibps.in"),
    ("IBPS PO", r"CRP[- ]?PO|PO/MT", "Banking", "ibps.in"),
    ("IBPS Clerk", r"Clerk", "Banking", "ibps.in"),
    ("IBPS SO", r"CRP[- ]?SPL|Specialist Officer", "Banking", "ibps.in"),
    ("IBPS Recruitment", r"in IBPS|Recruitment .* IBPS", "Banking", "ibps.in"),
]
