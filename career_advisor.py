"""AI career recommendation based on resume and goals."""

from src.gemini_service import generate

CAREER_PROMPT = """You are an expert career coach for tech roles.

Based on this resume and optional job description, recommend:
1. Top 3 suitable job titles (with fit % estimate)
2. Best industry sectors to target
3. Strengths to highlight in applications
4. Critical gaps to fix in the next 90 days
5. One-sentence elevator pitch for LinkedIn

Resume:
{resume}

Job target (optional):
{job}

Target role preference: {target_role}

Be encouraging, specific, and actionable."""


def recommend_career(
    resume_text: str,
    job_text: str = "",
    target_role: str = "AI Engineer",
) -> str:
    return generate(
        CAREER_PROMPT.format(
            resume=resume_text[:10000],
            job=job_text[:6000] or "Not specified",
            target_role=target_role,
        )
    )
