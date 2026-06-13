"""Sample data for demo mode without file uploads."""

from pathlib import Path

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"


def _read(name: str) -> str:
    path = SAMPLES_DIR / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def get_sample_resume() -> str:
    return _read("sample_resume.txt")


def get_sample_job() -> str:
    return _read("sample_job_description.txt")


def get_sample_study_notes() -> str:
    return _read("sample_study_notes.txt")
