# 📚 StudyTrack

A full-stack study session tracker. Log what you study, see daily totals, subject breakdowns and your study streak.

**Stack:** Python · Flask · SQLite · HTML/CSS/JavaScript · Chart.js · pytest · GitHub Actions

## Features
- Add / delete study sessions (subject, minutes, note)
- Dashboard: total hours, current streak, last-7-days chart, time-by-subject chart
- REST API with input validation
- Automated tests + CI on every push
- Light/dark mode, mobile friendly

## Run it
```bash
git clone https://github.com/<your-username>/studytrack.git
cd studytrack
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py        # open http://127.0.0.1:5000
pytest               # run tests
```

## API
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/sessions` | List sessions |
| POST | `/api/sessions` | Add `{subject, minutes, note?, day?}` |
| DELETE | `/api/sessions/<id>` | Remove a session |
| GET | `/api/stats` | Totals, streak, charts data |

## What I learned
_(Fill this in as you build - recruiters love this section.)_

## Roadmap
See [PLAN.md](PLAN.md).
