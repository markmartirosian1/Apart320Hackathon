from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx


def load_env(path: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def main() -> None:
    env_path = ".env" if Path(".env").exists() else "scripts/.env"
    if not Path(env_path).exists():
        raise SystemExit("No .env found at project root or scripts/.env")

    env = load_env(env_path)
    key = env.get("ANTHROPIC_API_KEY", "")
    if not key:
        raise SystemExit("ANTHROPIC_API_KEY is missing")

    headers = {
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    with httpx.Client(timeout=30.0) as client:
        resp = client.get("https://api.anthropic.com/v1/models", headers=headers)

    print("Anthropic /v1/models check")
    print(f"status_code: {resp.status_code}")
    print(f"request_id: {resp.headers.get('request-id', 'n/a')}")

    # Print non-secret identifying headers if present.
    interesting_headers = [
        "anthropic-organization-id",
        "x-anthropic-organization-id",
        "anthropic-workspace-id",
        "x-anthropic-workspace-id",
    ]
    found_any = False
    for h in interesting_headers:
        if h in resp.headers:
            print(f"{h}: {resp.headers[h]}")
            found_any = True
    if not found_any:
        print("org/workspace headers: not exposed on this endpoint")

    if resp.status_code == 200:
        payload: dict[str, Any] = resp.json()
        data = payload.get("data", [])
        model_ids = [m.get("id", "<unknown>") for m in data if isinstance(m, dict)]
        print(f"model_count: {len(model_ids)}")
        preview = model_ids[:10]
        print("sample_models:")
        for m in preview:
            print(f"  - {m}")
    else:
        try:
            err = resp.json()
            print("error_body:")
            print(json.dumps(err, indent=2)[:1000])
        except Exception:
            print("error_body (raw):")
            print(resp.text[:1000])
        raise SystemExit(1)


if __name__ == "__main__":
    main()

