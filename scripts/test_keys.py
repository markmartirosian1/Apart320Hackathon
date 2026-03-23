from __future__ import annotations

from pathlib import Path


def load_env(path: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def save_env(path: str, values: dict[str, str]) -> None:
    lines: list[str] = []
    seen: set[str] = set()
    original = Path(path).read_text(encoding="utf-8").splitlines()
    for raw in original:
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            lines.append(line)
            continue
        k = stripped.split("=", 1)[0].strip()
        if k in values:
            lines.append(f'{k}="{values[k]}"')
            seen.add(k)
        else:
            lines.append(line)

    for k, v in values.items():
        if k not in seen:
            lines.append(f'{k}="{v}"')

    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def pick_anthropic_models(env: dict[str, str]) -> tuple[bool, str, str, str]:
    """
    Returns: (ok, message, attacker_model, monitor_model)
    """
    try:
        from anthropic import Anthropic
    except Exception as e:
        return False, f"dependency error: {type(e).__name__}: {e}", "", ""

    key = env.get("ANTHROPIC_API_KEY", "")
    if not key:
        return False, "ANTHROPIC_API_KEY is empty", "", ""

    try:
        client = Anthropic(api_key=key)
        models = [m.id for m in client.models.list(limit=50).data]
    except Exception as e:
        return False, f"could not list models: {type(e).__name__}: {str(e)[:220]}", "", ""

    if not models:
        return False, "no models returned by Anthropic API", "", ""

    # Prefer latest-looking IDs by lexicographic order.
    opus = sorted([m for m in models if "opus" in m.lower()], reverse=True)
    sonnet = sorted([m for m in models if "sonnet" in m.lower()], reverse=True)

    monitor_model = opus[0] if opus else models[0]
    attacker_model = sonnet[0] if sonnet else monitor_model

    msg = f"selected attacker={attacker_model}, monitor={monitor_model}"
    return True, msg, attacker_model, monitor_model


def test_anthropic(env: dict[str, str]) -> tuple[bool, str]:
    try:
        from anthropic import Anthropic
    except Exception as e:
        return False, f"dependency error: {type(e).__name__}: {e}"

    key = env.get("ANTHROPIC_API_KEY", "")
    model = env.get("ANTHROPIC_MONITOR_MODEL") or env.get("ANTHROPIC_ATTACKER_MODEL")
    if not key:
        return False, "ANTHROPIC_API_KEY is empty"
    if not model:
        return False, "ANTHROPIC_*_MODEL is empty"

    try:
        client = Anthropic(api_key=key)
        client.messages.create(
            model=model,
            max_tokens=8,
            messages=[{"role": "user", "content": "Reply with OK"}],
        )
        return True, f"ok (model={model})"
    except Exception as e:
        return False, f"api error: {type(e).__name__}: {str(e)[:220]}"


def test_openai(env: dict[str, str]) -> tuple[bool, str]:
    try:
        from openai import OpenAI
    except Exception as e:
        return False, f"dependency error: {type(e).__name__}: {e}"

    key = env.get("OPENAI_API_KEY", "")
    model = env.get("OPENAI_MONITOR_MODEL") or env.get("OPENAI_ATTACKER_MODEL") or "gpt-4o"
    if not key:
        return False, "OPENAI_API_KEY is empty"

    try:
        client = OpenAI(api_key=key)
        client.chat.completions.create(
            model=model,
            max_tokens=8,
            messages=[{"role": "user", "content": "Reply with OK"}],
        )
        return True, f"ok (model={model})"
    except Exception as e:
        return False, f"api error: {type(e).__name__}: {str(e)[:220]}"


def main() -> None:
    env_candidates = [".env", "scripts/.env"]
    env_path = ""
    for candidate in env_candidates:
        if Path(candidate).exists():
            env_path = candidate
            break
    if not env_path:
        raise SystemExit("No .env found at project root or scripts/.env")

    env = load_env(env_path)

    pick_ok, pick_msg, attacker_model, monitor_model = pick_anthropic_models(env)
    if pick_ok:
        save_env(
            env_path,
            {
                "ANTHROPIC_ATTACKER_MODEL": attacker_model,
                "ANTHROPIC_MONITOR_MODEL": monitor_model,
            },
        )
        env["ANTHROPIC_ATTACKER_MODEL"] = attacker_model
        env["ANTHROPIC_MONITOR_MODEL"] = monitor_model
        print(f"Anthropic model update: PASS - {pick_msg}")
    else:
        print(f"Anthropic model update: FAIL - {pick_msg}")

    a_ok, a_msg = test_anthropic(env)
    o_ok, o_msg = test_openai(env)

    print(f"Anthropic: {'PASS' if a_ok else 'FAIL'} - {a_msg}")
    print(f"OpenAI: {'PASS' if o_ok else 'FAIL'} - {o_msg}")

    if not (a_ok and o_ok):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

