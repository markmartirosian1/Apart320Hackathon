from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any


def ensure_parent_dir(path: str | Path) -> None:
    p = Path(path)
    if p.parent:
        p.parent.mkdir(parents=True, exist_ok=True)


def write_jsonl(path: str | Path, rows: list[dict[str, Any]]) -> None:
    ensure_parent_dir(path)
    with open(path, "a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def merge_jsonl_files(out_path: str | Path, *input_paths: str | Path) -> None:
    """Concatenate JSONL files in order (writes fresh out_path)."""
    ensure_parent_dir(out_path)
    with open(out_path, "w", encoding="utf-8") as out:
        for inp in input_paths:
            p = Path(inp)
            if not p.is_file():
                raise FileNotFoundError(str(p))
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        out.write(line if line.endswith("\n") else line + "\n")


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out


def sleep_seconds(seconds: float) -> None:
    if seconds <= 0:
        return
    time.sleep(seconds)


_JSON_OBJECT_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_json_object(text: str) -> dict[str, Any]:
    match = _JSON_OBJECT_RE.search(text)
    if not match:
        raise ValueError("No JSON object found in model output.")
    return json.loads(match.group(0))
