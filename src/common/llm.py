from __future__ import annotations

import os

from crewai import LLM

# Point CrewAI at the local proxy, never leak the real Nous key into app code.
_PROXY_BASE = os.getenv("OPENAI_BASE_URL", "http://localhost:9000/v1").rstrip("/")
_MODEL = os.getenv("CREWAI_MODEL", "stepfun/step-3.7-flash:free")
_PROXY_KEY = os.getenv("OPENAI_API_KEY", "proxy")

_LLM = None

def get_nous_llm():
    global _LLM
    if _LLM is None:
        _LLM = LLM(
            model=_MODEL,
            api_base=_PROXY_BASE,
            api_key=_PROXY_KEY,
            custom_llm_provider="openai",
        )
    return _LLM
