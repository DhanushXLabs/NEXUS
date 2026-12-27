"""External AI layer with swappable providers (synopsis section 12).

Priority: Gemini (free tier) if GEMINI_API_KEY is set, else OpenAI if its
key is set, else deterministic rule-based processing (fully offline).
"""

import logging
import re

from app.core.config import settings

logger = logging.getLogger(__name__)


def _clean(key: str | None) -> str:
    return (key or "").strip()


def active_provider() -> str:
    """One of 'gemini', 'openai', 'none'."""
    gemini_key = _clean(settings.GEMINI_API_KEY)
    if gemini_key and "xxxx" not in gemini_key:
        return "gemini"
    openai_key = _clean(settings.OPENAI_API_KEY)
    if openai_key and "xxxx" not in openai_key and openai_key.startswith("sk-"):
        return "openai"
    return "none"


def is_configured() -> bool:
    return active_provider() != "none"


def provider_name() -> str:
    provider = active_provider()
    if provider == "gemini":
        return f"ai:{settings.GEMINI_MODEL}"
    if provider == "openai":
        return f"ai:{settings.OPENAI_MODEL}"
    return "rule-based"


def _clean_json(text: str) -> str:
    s = text.strip()
    if s.startswith("```"):
        match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", s)
        if match:
            return match.group(1).strip()
    start = min([i for i in [s.find("{"), s.find("[")] if i != -1], default=-1)
    end = max(s.rfind("}"), s.rfind("]"))
    if start != -1 and end != -1 and end > start:
        return s[start:end + 1].strip()
    return s


def complete(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.8,
    max_tokens: int = 2000,
    json_mode: bool = False,
) -> str:
    """Call the active AI provider with fallback support."""
    provider = active_provider()
    openai_key = _clean(settings.OPENAI_API_KEY)
    has_openai = openai_key and "xxxx" not in openai_key and openai_key.startswith("sk-")

    if provider == "gemini":
        try:
            return _gemini(system_prompt, user_prompt, temperature,
                           max_tokens, json_mode)
        except Exception as exc:
            logger.warning("Gemini completion failed: %s", exc)
            if has_openai:
                logger.info("Falling back from Gemini to OpenAI...")
                return _openai(system_prompt, user_prompt, temperature,
                               max_tokens, json_mode)
            raise

    if provider == "openai":
        return _openai(system_prompt, user_prompt, temperature,
                       max_tokens, json_mode)

    raise RuntimeError("No AI API key configured")


def _openai(system_prompt: str, user_prompt: str, temperature: float,
            max_tokens: int, json_mode: bool) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=_clean(settings.OPENAI_API_KEY))
    kwargs: dict = {
        "model": settings.OPENAI_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    response = client.chat.completions.create(**kwargs)
    text = (response.choices[0].message.content or "").strip()
    return _clean_json(text) if json_mode else text


def _gemini(system_prompt: str, user_prompt: str, temperature: float,
            max_tokens: int, json_mode: bool) -> str:
    from google import genai

    client = genai.Client(api_key=_clean(settings.GEMINI_API_KEY))
    config: dict = {
        "temperature": temperature,
        "max_output_tokens": max_tokens,
    }
    if json_mode:
        config["response_mime_type"] = "application/json"
    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=f"{system_prompt}\n\n{user_prompt}",
        config=config,
    )
    text = (response.text or "").strip()
    if not text:
        raise RuntimeError("Empty response from Gemini")
    return _clean_json(text) if json_mode else text
