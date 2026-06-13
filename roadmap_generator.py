"""Module 5: Learning roadmap generator."""

from src.gemini_service import generate

ROADMAP_PROMPT = """Create a {duration} learning roadmap.

Goal role: {goal}
Current skills: {current_skills}
Missing skills to cover: {missing_skills}

Structure by month/week with:
- Topics to study
- Practice projects
- Milestones to track progress

Make it realistic for someone studying part-time (~10-15 hrs/week)."""


def generate_roadmap(
    goal: str,
    current_skills: str,
    missing_skills: str = "",
    duration: str = "3-month",
) -> str:
    return generate(
        ROADMAP_PROMPT.format(
            duration=duration,
            goal=goal,
            current_skills=current_skills[:4000],
            missing_skills=missing_skills[:3000] or "Infer from goal role",
        )
    )
