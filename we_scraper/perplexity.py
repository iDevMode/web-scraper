"""Thin wrapper around the Perplexity chat completions API."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import requests

PERPLEXITY_URL = "https://api.perplexity.ai/chat/completions"
DEFAULT_MODEL = "sonar-pro"


class PerplexityError(RuntimeError):
    pass


@dataclass
class PerplexityResponse:
    content: str
    citations: list[str]
    raw: dict[str, Any]


def query(
    prompt: str,
    *,
    system: str | None = None,
    model: str = DEFAULT_MODEL,
    api_key: str | None = None,
    timeout: float = 60.0,
) -> PerplexityResponse:
    key = api_key or os.environ.get("PERPLEXITY_API_KEY")
    if not key:
        raise PerplexityError(
            "PERPLEXITY_API_KEY is not set. Export it or pass api_key=..."
        )

    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {"model": model, "messages": messages}
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }

    resp = requests.post(PERPLEXITY_URL, json=payload, headers=headers, timeout=timeout)
    if resp.status_code >= 400:
        raise PerplexityError(f"Perplexity API {resp.status_code}: {resp.text}")

    data = resp.json()
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise PerplexityError(f"Unexpected response shape: {data}") from exc

    citations = data.get("citations") or []
    return PerplexityResponse(content=content, citations=citations, raw=data)
