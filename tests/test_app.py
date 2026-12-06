"""Tests for AI Resume Builder & ATS Checker."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient
from app.main import app
from app.ats import ats_score, match_job, rewrite_bullets, extract_skills, extract_keywords
from app.builder import build_resume_pdf

client = TestClient(app)
SAMPLE = open(os.path.join(os.path.dirname(__file__), "..", "samples", "sample_resume.txt")).read()
JD = open(os.path.join(os.path.dirname(__file__), "..", "samples", "job_description.txt")).read()

def test_ats_sample_scores_well():
    r = ats_score(SAMPLE)
    assert r["score"] >= 70, r
    assert r["word_count"] > 200

def test_ats_empty_is_low():
    assert ats_score("")["score"] < 40

def test_ats_breakdown_sums_to_total():
    r = ats_score(SAMPLE)
    assert sum(v["score"] for v in r["breakdown"].values()) == r["score"]

def test_ats_missing_contact_gives_fix():
    r = ats_score("SUMMARY\nPython developer with skills.")
    assert any("email" in f.lower() for f in r["fixes"])

def test_extract_skills():
    assert "python" in extract_skills(SAMPLE)
    assert "fastapi" in extract_skills(SAMPLE)

def test_match_job():
    r = match_job(SAMPLE, JD)
    assert r["score"] >= 50, r
    assert "python" in r["matched_keywords"]

def test_match_empty_jd():
    assert match_job(SAMPLE, "")["score"] == 0

def test_rewrite_bullets():
    out = rewrite_bullets(["Worked on the website", "Responsible for support"])
    assert len(out) == 2
    assert out[0]["tips"]

def test_build_pdf():
    pdf = build_resume_pdf({"name": "Test Person", "email": "t@example.com",
        "summary": "Python dev", "skills": ["Python"], "experience": [],
        "education": [], "projects": []})
    assert pdf[:4] == b"%PDF"

def test_api_health():
    assert client.get("/api/health").json()["status"] == "ok"

def test_api_ats_text():
    r = client.post("/api/ats/text", json={"text": SAMPLE})
    assert r.status_code == 200 and r.json()["score"] >= 70

def test_api_match():
    r = client.post("/api/match", json={"resume_text": SAMPLE, "job_text": JD})
    assert r.status_code == 200 and r.json()["score"] >= 50

def test_api_rewrite():
    r = client.post("/api/rewrite", json={"bullets": ["Worked on the website"]})
    assert r.status_code == 200 and r.json()["results"]

def test_api_build_pdf():
    r = client.post("/api/build", json={"name": "Test", "email": "t@example.com", "skills": ["Python"]})
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"

def test_home_page():
    r = client.get("/")
    assert r.status_code == 200 and "ATS" in r.text
