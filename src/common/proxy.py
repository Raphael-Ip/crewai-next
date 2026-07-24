from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="Nous Inference Proxy", version="1.0.0")

# ---------------------------------------------------------------------------
# Load Nous credential from Hermes auth.json (read-only; never written to disk)
# ---------------------------------------------------------------------------
AUTH_PATHS = [
    Path(r"C:\Users\slig_ma\AppData\Local\hermes\auth.json"),
    Path.home() / ".hermes" / "auth.json",
]


def load_nous_key() -> str:
    # 1) Environment
    for env_var in ("NOUS_AGENT_KEY", "OPENAI_API_KEY"):
        key = os.getenv(env_var, "").strip()
        if key:
            return key

    # 2) Hermes auth.json
    for p in AUTH_PATHS:
        if not p.exists():
            continue
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            # Shape: {"providers": {"nous": {"agent_key": "..."}}}
            providers = obj.get("providers", {})
            key = providers.get("nous", {}).get("agent_key", "")
            if key:
                return key
            # Legacy shape: {"nous": {"agent_key": "..."}}
            key = obj.get("nous", {}).get("agent_key", "")
            if key:
                return key
        except Exception:
            continue

    return ""


NOUS_KEY = load_nous_key()
NOUS_BASE = "https://inference-api.nousresearch.com/v1"

if not NOUS_KEY:
    print(
        "ERROR: No Nous agent_key found. Set NOUS_AGENT_KEY/OPENAI_API_KEY "
        "or ensure C:\\Users\\slig_ma\\AppData\\Local\\hermes\\auth.json exists.",
        file=sys.stderr,
    )
    sys.exit(1)

print(f"[nous-proxy] Loaded Nous key ({len(NOUS_KEY)} chars)")
print(f"[nous-proxy] Base URL: {NOUS_BASE}")


# ---------------------------------------------------------------------------
# OpenAI-compatible proxy endpoints
# ---------------------------------------------------------------------------

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    # Strip Nous prefix if litellm/CrewAI passes it
    model = body.get("model", "")
    if model.startswith(("nous/", "openai/nous/")):
        body["model"] = model.split("/", 1)[-1]

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            f"{NOUS_BASE}/chat/completions",
            json=body,
            headers={"Authorization": f"Bearer {NOUS_KEY}"},
        )
    return JSONResponse(content=resp.json(), status_code=resp.status_code)


@app.get("/v1/models")
async def list_models():
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            f"{NOUS_BASE}/models",
            headers={"Authorization": f"Bearer {NOUS_KEY}"},
        )
    return JSONResponse(content=resp.json(), status_code=resp.status_code)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9000, log_level="info")
