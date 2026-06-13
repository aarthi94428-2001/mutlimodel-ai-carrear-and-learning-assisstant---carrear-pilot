"""Module 3: Skill gap analysis."""

from src.gemini_service import generate

GAP_PROMPT = """The user wants the role: {target_role}

Current Skills (from resume/analysis):
{current_skills}

Job requirements (if provided):
{job_requirements}

Provide:
1. Missing skills ranked by priority (High / Medium / Low)
2. Why each skill matters for this role
3. Estimated time to learn each (weeks)
4. Quick wins (skills learnable in under 2 weeks)

Be specific and actionable."""


def analyze_skill_gap(
    target_role: str,
    current_skills: str,
    job_requirements: str = "",
) -> str:
    return generate(
        GAP_PROMPT.format(
            target_role=target_role,
            current_skills=current_skills[:6000],
            job_requirements=job_requirements[:4000] or "Not provided",
        )
    )
