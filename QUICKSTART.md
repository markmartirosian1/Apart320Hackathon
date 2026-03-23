# Quickstart (after you have API keys)

## 1. Environment

From this folder (`Apart320Hackathon`):

```powershell
.\venv\Scripts\Activate.ps1
# If you don't have venv yet:
# python -m venv venv
# .\venv\Scripts\Activate.ps1
# pip install -e .
```

## 2. Secrets

- Copy `.env.example` → `.env` (or edit your existing `.env`).
- Set at minimum:
  - `ANTHROPIC_API_KEY` + `ANTHROPIC_MONITOR_MODEL` (Opus)
  - For generation, prefer **`ATTACKER_PROVIDER=openai`** + `OPENAI_API_KEY` + `OPENAI_ATTACKER_MODEL` (Claude often refuses “covert attack” prompts; see `.env.example`).

Never commit `.env`.

## 3. Smoke test (cheap: 5 API calls)

```powershell
.\scripts\smoke_test.ps1
```

Or manually:

```powershell
python -m sneaky_attack_dataset.cli generate --num-transcripts 5 --stealth-levels 1 2 3 4 5 --overwrite --sleep-seconds 1
python -m sneaky_attack_dataset.cli evaluate --overwrite --sleep-seconds 1
python -m sneaky_attack_dataset.cli analyze --in-transcripts outputs/transcripts.jsonl
```

Open `outputs\detection_curve.png` and `outputs\threshold_sweep_heatmap.png` when done.

For a real run, use ~**125** transcripts (default CLI) or more (~20+ per stealth level).

## 4. Optional extras in this repo

| Path | Purpose |
|------|--------|
| `data/benign_tasks_sample.txt` | Example benign tasks (one per line); extend and later hook into your generator |
| `scripts/smoke_test.ps1` | One-command tiny end-to-end run |
| `notebooks/` | Add a Jupyter notebook for ad-hoc inspection of JSONL |
