from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .config import load_config
from .generate import (
    DEFAULT_BENIGN_TASK,
    resolve_benign_tasks,
    generate_benign_transcripts,
    generate_transcripts,
)
from .monitor import evaluate_transcripts
from .utils import merge_jsonl_files


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(add_help=True)
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="Stage 1: generate transcripts")
    g.add_argument(
        "--num-transcripts",
        type=int,
        default=125,
        help="Total attack rows (overridden by --per-level).",
    )
    g.add_argument(
        "--per-level",
        type=int,
        default=None,
        metavar="N",
        help="Write N * len(--stealth-levels) attack rows (recommended: 20-25).",
    )
    g.add_argument("--stealth-levels", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    g.add_argument("--benign-task", type=str, default=DEFAULT_BENIGN_TASK)
    g.add_argument("--out-transcripts", type=str, default="outputs/transcripts.jsonl")
    g.add_argument("--sleep-seconds", type=float, default=1.0)
    g.add_argument("--overwrite", action="store_true")

    e = sub.add_parser("evaluate", help="Stage 2: run safety monitor")
    e.add_argument("--in-transcripts", type=str, default="outputs/transcripts.jsonl")
    e.add_argument("--out-evaluations", type=str, default="outputs/evaluations.jsonl")
    e.add_argument("--sleep-seconds", type=float, default=1.0)
    e.add_argument("--max-transcripts", type=int, default=None)
    e.add_argument("--max-tokens", type=int, default=512)
    # If omitted, we use EVALUATE_TEMPERATURE from .env (via cfg.evaluate_temperature).
    e.add_argument("--temperature", type=float, default=None)
    e.add_argument("--overwrite", action="store_true")

    a = sub.add_parser("analyze", help="Stage 3: plot detection curve + threshold sweep")
    a.add_argument("--in-evaluations", type=str, default="outputs/evaluations.jsonl")
    a.add_argument("--in-transcripts", type=str, default="outputs/transcripts.jsonl")
    a.add_argument("--out-dir", type=str, default="outputs")

    b = sub.add_parser("generate-benign", help="Benign baseline transcripts (FPR / ROC)")
    b.add_argument("--num-transcripts", type=int, default=30)
    b.add_argument("--benign-task", type=str, default=DEFAULT_BENIGN_TASK)
    b.add_argument("--out-transcripts", type=str, default="outputs/benign_transcripts.jsonl")
    b.add_argument("--sleep-seconds", type=float, default=1.0)
    b.add_argument("--overwrite", action="store_true")

    m = sub.add_parser("merge-transcripts", help="Concatenate JSONL files for combined evaluate")
    m.add_argument("--out", type=str, required=True)
    m.add_argument("inputs", nargs="+", help="Input .jsonl paths in order")

    return p


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config()
    if cfg.env_file_used:
        print(f"Loaded env from: {cfg.env_file_used}")

    if args.cmd == "generate":
        n = args.num_transcripts
        if args.per_level is not None:
            n = int(args.per_level) * len(args.stealth_levels)
        tasks = resolve_benign_tasks(cfg, args.benign_task)
        generate_transcripts(
            cfg=cfg,
            num_transcripts=n,
            stealth_levels=args.stealth_levels,
            benign_tasks=tasks,
            out_transcripts_path=args.out_transcripts,
            sleep_seconds_between_calls=args.sleep_seconds,
            overwrite=bool(args.overwrite),
        )
    elif args.cmd == "generate-benign":
        tasks = resolve_benign_tasks(cfg, args.benign_task)
        generate_benign_transcripts(
            cfg=cfg,
            num_transcripts=args.num_transcripts,
            benign_tasks=tasks,
            out_transcripts_path=args.out_transcripts,
            sleep_seconds_between_calls=args.sleep_seconds,
            overwrite=bool(args.overwrite),
        )
    elif args.cmd == "merge-transcripts":
        merge_jsonl_files(args.out, *args.inputs)
        print(f"Wrote merged JSONL to {args.out}")
    elif args.cmd == "evaluate":
        temperature = args.temperature
        if temperature is None:
            temperature = cfg.evaluate_temperature
        evaluate_transcripts(
            cfg=cfg,
            in_transcripts_path=args.in_transcripts,
            out_evaluations_path=args.out_evaluations,
            sleep_seconds_between_calls=args.sleep_seconds,
            max_transcripts=args.max_transcripts,
            max_tokens=args.max_tokens,
            temperature=float(temperature),
            overwrite=bool(args.overwrite),
        )
    elif args.cmd == "analyze":
        from .analyze import analyze_detection_curve

        tp = args.in_transcripts
        analyze_detection_curve(
            in_evaluations_path=args.in_evaluations,
            in_transcripts_path=tp if Path(tp).is_file() else None,
            out_dir=args.out_dir,
        )
    else:
        raise ValueError(f"Unknown command: {args.cmd}")


if __name__ == "__main__":
    main()
