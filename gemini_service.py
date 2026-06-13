"""Central Gemini service with model fallback, retries, and token-friendly prompt handling."""

import logging
import time
from typing import Iterable

import google.generativeai as genai
from google.api_core import exceptions as api_exceptions

from src.config import get_gemini_api_key, get_gemini_model

LOGGER = logging.getLogger(__name__)
if not LOGGER.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    LOGGER.addHandler(handler)
LOGGER.setLevel(logging.INFO)

DEFAULT_GEMINI_MODEL = "models/gemini-flash-latest"
FALLBACK_GEMINI_MODELS = [
    "models/gemini-2.5-flash",
    "models/gemini-2.5-pro",
    "models/gemini-pro-latest",
    "models/gemini-2.5-flash-lite",
    "models/gemini-2.0-flash",
]
MAX_PROMPT_CHARS = 12000
MAX_RETRIES = 3
INITIAL_BACKOFF_SECONDS = 1.0


class GeminiError(Exception):
    """Base exception for Gemini service issues."""


class GeminiModelNotFoundError(GeminiError):
    """Raised when the selected Gemini model is not available."""


class GeminiQuotaError(GeminiError):
    """Raised when all fallback models are unavailable due to quota or limit issues."""


class GeminiRateLimitError(GeminiError):
    """Raised when Gemini returns too many requests or rate-limiting errors."""


class GeminiInvalidAPIKeyError(GeminiError):
    """Raised when the Gemini API key is invalid or missing."""


class GeminiNetworkError(GeminiError):
    """Raised when Gemini requests fail due to network or transport issues."""


def _configure() -> None:
    api_key = get_gemini_api_key()
    if not api_key:
        raise GeminiInvalidAPIKeyError(
            "Gemini API key is not configured. Add `GEMINI_API_KEY` in `.env`, use the sidebar, "
            "or store it in Streamlit secrets."
        )
    genai.configure(api_key=api_key)
    LOGGER.debug("Gemini API configured successfully.")


def _normalize_prompt(prompt: str) -> str:
    prompt = prompt.strip()
    if len(prompt) > MAX_PROMPT_CHARS:
        LOGGER.warning(
            "Truncating prompt from %d to %d chars to preserve quota and avoid large requests.",
            len(prompt),
            MAX_PROMPT_CHARS,
        )
        prompt = prompt[:MAX_PROMPT_CHARS]
    return prompt


def _normalize_model_name(model_name: str) -> str:
    model_name = model_name.strip()
    if not model_name:
        return model_name
    if model_name.startswith("models/"):
        return model_name
    return f"models/{model_name}"


def _get_model_candidates() -> list[str]:
    chosen_model = _normalize_model_name(get_gemini_model()) or DEFAULT_GEMINI_MODEL
    priority_models = [DEFAULT_GEMINI_MODEL] + FALLBACK_GEMINI_MODELS
    candidates = [chosen_model] if chosen_model else []
    for model_name in priority_models:
        normalized = _normalize_model_name(model_name)
        if normalized not in candidates:
            candidates.append(normalized)
    LOGGER.debug("Gemini model candidates: %s", candidates)
    return candidates


def _classify_exception(exc: Exception) -> str:
    message = str(exc).lower()
    if "api key" in message or "unauthorized" in message or "invalid credentials" in message:
        return "invalid_api_key"
    if "quota" in message or "exceeded" in message:
        return "quota"
    if "rate limit" in message or "429" in message or "too many requests" in message:
        return "rate_limit"
    if "not found" in message or "404" in message or "unsupported" in message:
        return "model_not_found"
    if isinstance(exc, api_exceptions.GoogleAPICallError):
        return "network"
    return "other"


def _wrap_exception(exc: Exception, model_name: str) -> GeminiError:
    category = _classify_exception(exc)
    message = f"Gemini request failed for model '{model_name}': {exc}"
    if category == "invalid_api_key":
        return GeminiInvalidAPIKeyError(
            "Invalid Gemini API key. Confirm your key is active and has access to Gemini. "
            "If you are using a browser-provided key, try a new key from AI Studio."
        )
    if category == "quota":
        return GeminiQuotaError(
            message + " This may be due to quota exhaustion or billing restrictions."
        )
    if category == "rate_limit":
        return GeminiRateLimitError(
            message + " Gemini returned a rate limit response."
        )
    if category == "model_not_found":
        return GeminiModelNotFoundError(
            message + " The model may be unsupported or unavailable for your API version."
        )
    if category == "network":
        return GeminiNetworkError(
            message + " A network or transport error occurred."
        )
    return GeminiError(message)


def _generate_with_model(model_name: str, prompt: str, temperature: float) -> str:
    LOGGER.info("Sending prompt to Gemini model %s", model_name)
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(temperature=temperature),
    )
    if not getattr(response, "text", None):
        raise GeminiError("Gemini returned an empty response.")
    return response.text.strip()


def generate(prompt: str, temperature: float = 0.4) -> str:
    """Send a prompt to Gemini and return the text response with fallback and retry handling."""
    _configure()
    prompt = _normalize_prompt(prompt)
    candidates = _get_model_candidates()
    last_error: GeminiError | None = None

    for model_name in candidates:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return _generate_with_model(model_name, prompt, temperature)
            except Exception as exc:
                wrapped_error = _wrap_exception(exc, model_name)
                category = _classify_exception(exc)
                LOGGER.warning(
                    "Gemini attempt %s/%s failed for %s: %s",
                    attempt,
                    MAX_RETRIES,
                    model_name,
                    wrapped_error,
                )
                last_error = wrapped_error
                if category == "invalid_api_key":
                    raise wrapped_error
                if category == "model_not_found":
                    break
                if attempt >= MAX_RETRIES:
                    break
                backoff = INITIAL_BACKOFF_SECONDS * (2 ** (attempt - 1))
                LOGGER.info("Retrying %s after %.1f seconds", model_name, backoff)
                time.sleep(backoff)

    if last_error is None:
        raise GeminiError("Gemini request failed without a specific error.")

    if isinstance(last_error, GeminiModelNotFoundError):
        raise GeminiModelNotFoundError(
            "Unable to use any fallback Gemini models. Check that your model names are valid and "
            "that the configured API key supports Gemini."
        ) from last_error
    if isinstance(last_error, GeminiInvalidAPIKeyError):
        raise last_error
    raise GeminiQuotaError(
        "Gemini is unavailable due to quota or rate limit issues across all supported models. "
        "Try again later, use a different API key, or set a billable project."
    )


def is_configured() -> bool:
    return bool(get_gemini_api_key())
