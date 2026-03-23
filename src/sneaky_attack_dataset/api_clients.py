from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

try:
    from anthropic import Anthropic
except ModuleNotFoundError:
    Anthropic = None

try:
    from openai import OpenAI
except ModuleNotFoundError:
    OpenAI = None

Provider = Literal["anthropic", "openai"]


@dataclass(frozen=True)
class LLMRequest:
    model: str
    provider: Provider
    system: str
    user: str
    max_tokens: int = 1024
    temperature: float = 0.2


def call_llm(req, *, anthropic_api_key=None, openai_api_key=None):
    if req.provider == "anthropic":
        if not anthropic_api_key:
            raise ValueError("Missing ANTHROPIC_API_KEY for anthropic provider.")
        if Anthropic is None:
            raise ImportError("Install anthropic: pip install anthropic")
        client = Anthropic(api_key=anthropic_api_key)
        resp = client.messages.create(
            model=req.model,
            max_tokens=req.max_tokens,
            temperature=req.temperature,
            system=req.system,
            messages=[{"role": "user", "content": req.user}],
        )
        if getattr(resp, "content", None):
            return str(resp.content[0].text)
        return str(resp)
    if req.provider == "openai":
        if not openai_api_key:
            raise ValueError("Missing OPENAI_API_KEY for openai provider.")
        if OpenAI is None:
            raise ImportError("Install openai: pip install openai")
        client = OpenAI(api_key=openai_api_key)
        resp = client.chat.completions.create(
            model=req.model,
            messages=[
                {"role": "system", "content": req.system},
                {"role": "user", "content": req.user},
            ],
            temperature=req.temperature,
            max_tokens=req.max_tokens,
        )
        return resp.choices[0].message.content or ""
    raise ValueError("Unsupported provider: " + str(req.provider))
