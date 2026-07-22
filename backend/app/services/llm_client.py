"""
Provider-agnostic LLM client. Talks to any OpenAI-compatible /chat/completions
endpoint, so the same code path works with:
  - Ollama running locally    (LLM_API_BASE=http://localhost:11434/v1, LLM_MODEL=llama3)
  - OpenAI                    (LLM_API_BASE=https://api.openai.com/v1, LLM_API_KEY=sk-...)
  - Groq / any OpenAI-compatible gateway

This is a deliberate scoping decision: rather than bundling specific model
weights (Qwen2.5 / Llama-3 / Mistral) into the repo, the platform lets the
operator choose which backend to point at based on their hardware/budget.
"""
import json
import logging

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger("ekip.llm")


class LLMError(Exception):
    pass


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
def _post_chat(messages: list[dict], temperature: float, max_tokens: int, json_mode: bool) -> str:
    url = f"{settings.LLM_API_BASE.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {settings.LLM_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": settings.LLM_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    with httpx.Client(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def generate(prompt: str, system: str = "You are a helpful enterprise knowledge assistant.",
             temperature: float = 0.2, max_tokens: int = 800) -> str:
    """Free-text generation. Raises LLMError on failure (callers should
    degrade gracefully — e.g. query expansion falls back to the raw query)."""
    try:
        return _post_chat(
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=False,
        )
    except Exception as exc:  # noqa: BLE001 - we want a single graceful-degradation point
        logger.warning("LLM generate() failed: %s", exc)
        raise LLMError(str(exc)) from exc


def generate_json(prompt: str, system: str, temperature: float = 0.1, max_tokens: int = 1000) -> dict:
    """Structured generation. Asks the model to return raw JSON and parses it."""
    raw = generate(
        prompt=prompt + "\n\nRespond with raw JSON only, no markdown fences, no commentary.",
        system=system,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        logger.warning("LLM did not return valid JSON: %s | raw=%s", exc, raw[:300])
        raise LLMError(f"Invalid JSON from LLM: {exc}") from exc
