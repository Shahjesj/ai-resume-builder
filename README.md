# AI Resume Builder & ATS Checker

Upload a resume, get an ATS score with plain-English fixes, match it against a job description, rewrite weak bullets, and build a clean resume PDF — free, local, no sign-up.

![UI](docs/screenshot.png)

## Features

- **ATS Check** — upload a resume PDF / DOCX / TXT or paste text. Score 0–100 with a breakdown: contact info, sections, keywords/skills, formatting, length, achievements — plus a fix list.
- **Job Match** — paste a job description, get a match score, matched keywords, and the missing keywords/skills to add.
- **Bullet Rewriter** — rule-based rewrites (action verbs, quantification, weak openers). Optional Gemini rewrite when `GEMINI_API_KEY` is set; works fully without a key.
- **Resume Builder** — fill a form (name, experience, education, skills, projects) and download a professional one-page PDF.
- **Web UI + API + CLI** — same engine behind all three.

## Sample results (real, generated from `samples/`)

| Check | Score |
|---|---|
| Sample resume ATS | **93/100** — "Excellent — ATS-ready" |
| Sample resume vs sample Python Backend Developer JD | **52/100** match |

The sample resume scores high on ATS structure; the JD match is lower because the sample job description asks for pytest, CI/CD and SaaS experience the sample resume doesn't mention — which is exactly what the missing-keywords list is for.

## Install & run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh            # opens http://127.0.0.1:8000
```

CLI:

```bash
.venv/bin/python cli.py ats samples/sample_resume.txt
.venv/bin/python cli.py match samples/sample_resume.txt samples/job_description.txt
.venv/bin/python cli.py rewrite "Worked on the website" "Responsible for support"
.venv/bin/python cli.py build resume.json --output resume.pdf
```

API: `GET /`, `GET /api/health`, `POST /api/ats` (file upload), `POST /api/ats/text`, `POST /api/match`, `POST /api/rewrite`, `POST /api/build` (returns PDF).

## Tests

```bash
.venv/bin/python -m pytest tests/ -q
# 15 passed
```

## Honest limitations

- ATS scoring is a heuristic (sections, keywords, formatting, length) — real ATS systems differ, and no score guarantees an interview.
- JD matching is keyword overlap, not semantic understanding; generic words in a job description count the same as technical ones.
- PDF/DOCX parsing reads text only — image-only (scanned) resumes won't parse.
- Gemini rewrites need a `GEMINI_API_KEY`; without it, rewrites are rule-based.

## Stack

Python, FastAPI, pypdf, python-docx, reportlab, HTML/CSS/JS. No database — everything runs in memory; nothing is uploaded anywhere.
