"""Build a clean, professional resume PDF from form data (reportlab)."""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

NAVY = HexColor("#1F2937")
ACCENT = HexColor("#2563EB")
GREY = HexColor("#6B7280")


def build_resume_pdf(data: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=18*mm, bottomMargin=15*mm,
                            leftMargin=18*mm, rightMargin=18*mm,
                            title=f"Resume - {data.get('name','')}")
    h1 = ParagraphStyle("h1", fontSize=22, leading=26, textColor=NAVY, spaceAfter=2)
    sub = ParagraphStyle("sub", fontSize=10, leading=13, textColor=GREY, spaceAfter=8)
    h2 = ParagraphStyle("h2", fontSize=12, leading=15, textColor=ACCENT, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("body", fontSize=10, leading=14, textColor=NAVY, spaceAfter=3)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=10, bulletIndent=2, spaceAfter=2)
    story = []
    story.append(Paragraph(data.get("name", "Your Name"), h1))
    contact = "  |  ".join(x for x in [data.get("email",""), data.get("phone",""), data.get("links","")] if x)
    if contact: story.append(Paragraph(contact, sub))
    story.append(HRFlowable(width="100%", color=ACCENT, thickness=1.2))
    if data.get("summary"):
        story.append(Paragraph("SUMMARY", h2))
        story.append(Paragraph(data["summary"], body))
    if data.get("experience"):
        story.append(Paragraph("EXPERIENCE", h2))
        for exp in data["experience"]:
            title = f"<b>{exp.get('role','')}</b> — {exp.get('company','')}"
            if exp.get("dates"): title += f"  <font color='#6B7280'>({exp['dates']})</font>"
            story.append(Paragraph(title, body))
            for b in exp.get("bullets", []):
                if b.strip(): story.append(Paragraph(b, bullet, bulletText="•"))
    if data.get("education"):
        story.append(Paragraph("EDUCATION", h2))
        for ed in data["education"]:
            story.append(Paragraph(f"<b>{ed.get('degree','')}</b> — {ed.get('school','')} <font color='#6B7280'>({ed.get('dates','')})</font>", body))
    if data.get("skills"):
        story.append(Paragraph("SKILLS", h2))
        story.append(Paragraph(", ".join(data["skills"]), body))
    if data.get("projects"):
        story.append(Paragraph("PROJECTS", h2))
        for p in data["projects"]:
            story.append(Paragraph(f"<b>{p.get('name','')}</b> — {p.get('description','')}", body))
    doc.build(story)
    return buf.getvalue()
