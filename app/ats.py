"""AI Resume Builder & ATS Checker — parsing, ATS scoring, JD matching."""
import re
from collections import Counter

STOPWORDS = set("""
a an the and or of to in for on with by at from as is are was were be been
we you your our their his her it its this that these those will would can could
should may might must shall do does did have has had not no yes if then than
so such more most other some any all each every both either neither one two
per via using used use based years year experience work job role team
""".split())

SKILL_KEYWORDS = [
    "python", "django", "flask", "fastapi", "sql", "postgresql", "mysql",
    "javascript", "typescript", "html", "css", "react", "node", "git",
    "docker", "aws", "rest api", "pandas", "numpy", "opencv", "machine learning",
    "ai", "llm", "gemini", "openai", "linux", "api", "tkinter", "flutter",
    "dart", "r", "sqlite", "mongodb", "redis", "kubernetes", "ci/cd",
    "testing", "pytest", "java", "c++", "go", "rust",
]

SECTIONS = {
    "summary": ["summary", "profile", "objective", "about"],
    "experience": ["experience", "work experience", "employment"],
    "education": ["education", "academic"],
    "skills": ["skills", "technical skills", "technologies"],
    "projects": ["projects", "portfolio"],
}

ACTION_VERBS = [
    "built", "developed", "created", "designed", "led", "managed", "improved",
    "increased", "reduced", "launched", "automated", "implemented", "delivered",
    "optimized", "shipped", "owned", "drove", "scaled", "architected",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{7,}\d)")
LINK_RE = re.compile(r"(https?://\S+|github\.com/\S+|linkedin\.com/\S+)")


def extract_text_from_bytes(data: bytes, filename: str) -> str:
    """Extract plain text from PDF / DOCX / TXT bytes."""
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        import io
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    if name.endswith(".docx"):
        import io
        from docx import Document
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    return data.decode("utf-8", errors="ignore")


def extract_skills(text: str) -> list[str]:
    low = text.lower()
    return sorted({s for s in SKILL_KEYWORDS if s in low})


def extract_keywords(text: str, top_n: int = 40) -> list[str]:
    words = re.findall(r"[a-z][a-z+#]{2,}", text.lower())
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    return [w for w, _ in Counter(words).most_common(top_n)]


def _section_present(text_low: str, aliases: list[str]) -> bool:
    return any(a in text_low for a in aliases)


def ats_score(text: str) -> dict:
    """Score a resume 0-100 for ATS-friendliness, with a breakdown."""
    text = (text or "").strip()
    low = text.lower()
    words = text.split()
    breakdown: dict[str, dict] = {}
    fixes: list[str] = []

    # Contact info (15)
    has_email = bool(EMAIL_RE.search(text))
    has_phone = bool(PHONE_RE.search(text))
    has_link = bool(LINK_RE.search(text))
    contact = (6 if has_email else 0) + (5 if has_phone else 0) + (4 if has_link else 0)
    breakdown["contact_info"] = {"score": contact, "max": 15,
        "detail": f"email={'yes' if has_email else 'no'}, phone={'yes' if has_phone else 'no'}, link={'yes' if has_link else 'no'}"}
    if not has_email: fixes.append("Add a professional email address at the top.")
    if not has_phone: fixes.append("Add a phone number so recruiters can reach you.")
    if not has_link: fixes.append("Add a GitHub or LinkedIn link.")

    # Sections (25)
    found = {k: _section_present(low, v) for k, v in SECTIONS.items()}
    sec_score = sum(5 for v in found.values() if v)
    breakdown["sections"] = {"score": sec_score, "max": 25,
        "detail": "present: " + ", ".join(k for k, v in found.items() if v) or "none"}
    for k, v in found.items():
        if not v:
            fixes.append(f"Add a '{k.title()}' section.")

    # Keywords / skills (25)
    skills = extract_skills(text)
    skill_score = min(25, len(skills) * 3)
    breakdown["keywords_skills"] = {"score": skill_score, "max": 25,
        "detail": f"{len(skills)} recognised skills: {', '.join(skills[:10]) or 'none'}"}
    if len(skills) < 5:
        fixes.append("Add more concrete technical skills (languages, tools, frameworks).")

    # Formatting / readability (15): bullets, short lines, no excessive caps
    bullet_lines = sum(1 for ln in text.splitlines() if ln.strip().startswith(("•", "-", "*")))
    fmt = 0
    if bullet_lines >= 3: fmt += 7
    elif bullet_lines >= 1: fmt += 3
    else: fixes.append("Use bullet points for experience — ATS parsers read them best.")
    long_lines = sum(1 for ln in text.splitlines() if len(ln) > 160)
    if long_lines == 0: fmt += 8
    elif long_lines <= 3: fmt += 4
    else: fixes.append("Shorten very long lines — keep each bullet to 1–2 lines.")
    breakdown["formatting"] = {"score": fmt, "max": 15,
        "detail": f"{bullet_lines} bullet lines, {long_lines} over-long lines"}

    # Length (10): 300–800 words is ideal for a 1-page resume
    n = len(words)
    if 300 <= n <= 800: length = 10
    elif 200 <= n < 300 or 800 < n <= 1100: length = 7
    elif 100 <= n < 200: length = 4
    else: length = 2
    breakdown["length"] = {"score": length, "max": 10, "detail": f"{n} words"}
    if n < 300: fixes.append("Your resume is short — add achievements and project detail.")
    if n > 800: fixes.append("Your resume is long — trim to one page (aim for 300–800 words).")

    # Achievements (10): action verbs + numbers/%
    verbs = sum(1 for v in ACTION_VERBS if v in low)
    numbers = len(re.findall(r"\d+%|\d+x|\$\d+|\d{2,}", text))
    ach = min(10, verbs + min(5, numbers))
    breakdown["achievements"] = {"score": ach, "max": 10,
        "detail": f"{verbs} action verbs, {numbers} quantified results"}
    if numbers == 0:
        fixes.append("Quantify achievements — add numbers, %, or scale (e.g. 'cut load time 40%').")
    if verbs < 3:
        fixes.append("Start bullets with strong action verbs: Built, Led, Improved, Shipped.")

    total = sum(v["score"] for v in breakdown.values())
    verdict = ("Excellent — ATS-ready" if total >= 80 else
               "Good — a few fixes will help" if total >= 60 else
               "Needs work — fix the items below" if total >= 40 else
               "Poor — rewrite with the fixes below")
    return {"score": total, "verdict": verdict, "word_count": n,
            "skills": skills, "breakdown": breakdown, "fixes": fixes}


def match_job(resume_text: str, job_text: str) -> dict:
    """Match a resume against a job description; return score + missing keywords."""
    jd_keywords = extract_keywords(job_text, top_n=50)
    resume_low = (resume_text or "").lower()
    matched = [k for k in jd_keywords if k in resume_low]
    missing = [k for k in jd_keywords if k not in resume_low]
    jd_skills = [s for s in SKILL_KEYWORDS if s in (job_text or "").lower()]
    missing_skills = [s for s in jd_skills if s not in resume_low]
    score = round(100 * len(matched) / max(1, len(jd_keywords))) if jd_keywords else 0
    return {"score": score, "matched_keywords": matched,
            "missing_keywords": missing, "missing_skills": missing_skills,
            "jd_keywords": jd_keywords}


def rewrite_bullets(bullets: list[str]) -> list[dict]:
    """Rule-based bullet improvements (works with no API key)."""
    out = []
    for b in bullets:
        b = (b or "").strip()
        if not b: continue
        tips = []
        improved = b
        if not any(b.lower().startswith(v) for v in ACTION_VERBS):
            tips.append("Start with an action verb (Built, Led, Improved).")
        if not re.search(r"\d", b):
            tips.append("Add a number or % to prove the impact.")
        if len(b.split()) > 30:
            tips.append("Shorten to one or two lines.")
        if b.lower().startswith(("responsible for", "worked on", "helped")):
            improved = re.sub(r"^(responsible for|worked on|helped with?)\s+", "Built ", b, flags=re.I)
            tips.append("Replaced a weak opener with a stronger verb.")
        out.append({"original": b, "improved": improved, "tips": tips})
    return out


def gemini_rewrite(bullets: list[str]) -> list[dict] | None:
    """Optional Gemini rewrite; returns None when no key is set."""
    import os
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    try:
        import urllib.request, json
        prompt = ("Rewrite these resume bullets to be concise, achievement-focused, "
                  "starting with action verbs and adding [X] where a number belongs. "
                  "Return JSON list of {original, improved}:\n" + "\n".join(bullets))
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}",
            data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        txt = data["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\[.*\]", txt, re.S)
        parsed = json.loads(m.group(0)) if m else []
        return [{"original": p.get("original", ""), "improved": p.get("improved", ""), "tips": ["AI rewrite (Gemini)"]} for p in parsed]
    except Exception:
        return None
