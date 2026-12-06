"""FastAPI app: ATS check, JD match, bullet rewrite, resume builder."""
import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import io

from app.ats import ats_score, match_job, rewrite_bullets, gemini_rewrite, extract_text_from_bytes, extract_skills
from app.builder import build_resume_pdf

app = FastAPI(title="AI Resume Builder & ATS Checker", version="1.0.0")
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "..", "static")), name="static")


class TextIn(BaseModel):
    text: str = ""


class MatchIn(BaseModel):
    resume_text: str = ""
    job_text: str = ""


class BulletsIn(BaseModel):
    bullets: list[str] = []


class BuildIn(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    links: str = ""
    summary: str = ""
    experience: list[dict] = []
    education: list[dict] = []
    skills: list[str] = []
    projects: list[dict] = []


@app.get("/", response_class=HTMLResponse)
def home():
    with open(os.path.join(os.path.dirname(__file__), "..", "static", "index.html")) as f:
        return f.read()


@app.get("/api/health")
def health():
    return {"status": "ok", "gemini": bool(os.environ.get("GEMINI_API_KEY"))}


@app.post("/api/ats")
async def ats_upload(file: UploadFile = File(None), text: str = Form("")):
    if file is not None and file.filename:
        data = await file.read()
        text = extract_text_from_bytes(data, file.filename)
    result = ats_score(text)
    result["text_preview"] = text[:500]
    return result


@app.post("/api/ats/text")
def ats_text(inp: TextIn):
    return ats_score(inp.text)


@app.post("/api/match")
def match(inp: MatchIn):
    return match_job(inp.resume_text, inp.job_text)


@app.post("/api/rewrite")
def rewrite(inp: BulletsIn):
    ai = gemini_rewrite(inp.bullets)
    if ai:
        return {"source": "gemini", "results": ai}
    return {"source": "rule-based", "results": rewrite_bullets(inp.bullets)}


@app.post("/api/build")
def build(inp: BuildIn):
    pdf = build_resume_pdf(inp.model_dump())
    return StreamingResponse(io.BytesIO(pdf), media_type="application/pdf",
                             headers={"Content-Disposition": "attachment; filename=resume.pdf"})
