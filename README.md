# Exam Alerts data

`notifications.json` lists recent exam notifications from official websites.
It is updated once a day by a GitHub Action (`.github/workflows/daily.yml`).

Every item links to the official notification. Always verify details on the
official website. This project is not affiliated with any government body.

## Sources
| Source | Category | How |
|---|---|---|
| nta.ac.in | Entrance Exams | Home page "latest" notices |
| ssc.gov.in | SSC | The notice-board API used by the SSC website |
| ibps.in | Banking | "CRP updates" page |

The scraper identifies itself as `ExamAlertsBot`, respects robots.txt, waits
between requests and runs once a day. Each site has its own small parser in
`scraper/sources/`, so a layout change only breaks that one site.

## Run locally
    python3 -m venv .venv && .venv/bin/pip install -r scraper/requirements.txt
    .venv/bin/python scraper/run.py
