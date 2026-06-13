"""ATS resume score estimation."""

from src.gemini_service import generate

ATS_PROMPT = """Score this resume for ATS (Applicant Tracking System) compatibility against this job.

Provide:
1. ATS Score: X/100
2. Formatting issues (if any)
3. Keyword density analysis
4. Section completeness (contact, summary, experience, skills, education)
5. Top 5 improvements to increase ATS score

Resume:
{resume}

Job (optional):
{job}

Be specific and actionable."""


def score_ats(resume_text: str, job_text: str = "") -> str:
    return generate(
        ATS_PROMPT.format(
            resume=resume_text[:10000],
            job=job_text[:6000] or "General tech role — use best practices",
        )
    )
