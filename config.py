import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env", override=True)

PLACEHOLDER_KEYS = {
    "",
    "your_gemini_api_key_here",
    "your-api-key",
    "changeme",
}

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_CHUNKS = 3
UPLOAD_DIR = ROOT_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _from_streamlit_secrets() -> str:
    try:
        import streamlit as st

        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return ""


def _from_session() -> str:
    try:
        import streamlit as st

        key = st.session_state.get("gemini_api_key", "")
        if key and key not in PLACEHOLDER_KEYS:
            return key.strip()
    except Exception:
        pass
    return ""


def get_gemini_api_key() -> str:
    for candidate in (
        _from_session(),
        os.getenv("GEMINI_API_KEY", "").strip(),
        _from_streamlit_secrets(),
    ):
        if candidate and candidate not in PLACEHOLDER_KEYS:
            return candidate
    return ""


def get_gemini_model() -> str:
    return os.getenv("GEMINI_MODEL", "models/gemini-flash-latest").strip() or "models/gemini-flash-latest"


# Backward-compatible module-level names (resolved at import; prefer getters in llm_client)
GEMINI_API_KEY = get_gemini_api_key()
GEMINI_MODEL = get_gemini_model()
