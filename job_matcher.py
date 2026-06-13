"""Module 2: Job description matching."""

from src.gemini_service import generate

MATCH_PROMPT = """Compare resume skills with job requirements.

Find and report:
1. Matching Skills
2. Missing Skills
3. Match Percentage (0-100%)
4. ATS-friendly keywords present in resume
5. ATS keywords missing from resume
6. Brief recommendation (2-3 sentences)

Resume:
{resume}

Job Description:
{job}

Format with clear headings."""


def match_job(resume_text: str, job_text: str) -> str:
    return generate(
        MATCH_PROMPT.format(
            resume=resume_text[:8000],
            job=job_text[:8000],
        )
    )
