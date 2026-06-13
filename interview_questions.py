"""Module 6: Interview question generator."""

from src.gemini_service import generate

INTERVIEW_PROMPT = """Generate {count} interview questions for: {role}

Level: {level}
Focus areas: {focus}

Include:
- {theory_count} conceptual/theory questions with brief expected answer points
- {coding_count} technical/coding or scenario questions
- {behavioral_count} behavioral questions (STAR format hints)

Number each question. Group by category."""


def generate_interview_questions(
    role: str,
    level: str = "Beginner",
    focus: str = "general",
    count: int = 15,
) -> str:
    theory = max(count // 2, 5)
    coding = max(count // 4, 3)
    behavioral = max(count - theory - coding, 2)
    return generate(
        INTERVIEW_PROMPT.format(
            count=count,
            role=role,
            level=level,
            focus=focus or "general technical and role-specific topics",
            theory_count=theory,
            coding_count=coding,
            behavioral_count=behavioral,
        )
    )
