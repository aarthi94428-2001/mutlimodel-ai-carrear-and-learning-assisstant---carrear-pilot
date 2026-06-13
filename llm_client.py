"""Legacy LLM client compatibility wrapper for Gemini service."""

from src.gemini_service import generate, is_configured

__all__ = ["generate", "is_configured"]
