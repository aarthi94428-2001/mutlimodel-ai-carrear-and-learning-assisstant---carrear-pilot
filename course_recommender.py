"""Module 4: Course recommendations."""

from src.gemini_service import generate

COURSE_PROMPT = """Recommend learning resources for these skills/topics:
{skills}

Include for each skill:
- 1 free YouTube course or playlist (with realistic channel/course name)
- 1 Coursera or free MOOC option
- 1 Udemy or similar paid option (mark as paid)

Prefer well-known, high-quality resources. Format as a numbered list grouped by skill.
Focus on free options first where possible."""


def recommend_courses(skills: str) -> str:
    return generate(COURSE_PROMPT.format(skills=skills[:3000]))
