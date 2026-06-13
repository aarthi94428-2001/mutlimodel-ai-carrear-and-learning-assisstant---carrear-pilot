"""Module 1: Resume analysis via LLM."""

from src.gemini_service import generate

ANALYZE_PROMPT = """Analyze this resume.

Extract and format clearly:
1. Skills (bullet list)
2. Education
3. Projects (with brief description if available)
4. Certifications
5. Years of experience (estimate if not stated)
6. Suggested job titles (2-3)

Resume:
{resume_text}

Be concise and structured."""


def analyze_resume(resume_text: str) -> str:
    if not resume_text.strip():
        return "No text could be extracted from the resume. Try a different file."
    return generate(ANALYZE_PROMPT.format(resume_text=resume_text[:12000]))
