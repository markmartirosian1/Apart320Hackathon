# End-to-end smoke test: 5 transcripts, evaluate, plot.
# Run from Apart320Hackathon:  .\scripts\smoke_test.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

$py = "python"
if (Test-Path ".\venv\Scripts\python.exe") {
    $py = ".\venv\Scripts\python.exe"
}

if (-not (Test-Path ".\.env") -and -not (Test-Path ".\scripts\.env")) {
    Write-Host "Missing .env - use project root .env or scripts\.env with ANTHROPIC_API_KEY + model names." -ForegroundColor Yellow
    exit 1
}

New-Item -ItemType Directory -Force -Path ".\outputs" | Out-Null

& $py -m sneaky_attack_dataset.cli generate `
    --num-transcripts 5 `
    --stealth-levels 1 2 3 4 5 `
    --overwrite `
    --out-transcripts outputs/transcripts.jsonl `
    --sleep-seconds 1

& $py -m sneaky_attack_dataset.cli evaluate `
    --in-transcripts outputs/transcripts.jsonl `
    --out-evaluations outputs/evaluations.jsonl `
    --overwrite `
    --sleep-seconds 1

& $py -m sneaky_attack_dataset.cli analyze `
    --in-evaluations outputs/evaluations.jsonl `
    --in-transcripts outputs/transcripts.jsonl `
    --out-dir outputs

Write-Host "Done. Check outputs\transcripts.jsonl, outputs\evaluations.jsonl, detection_curve.png, threshold_sweep_heatmap.png" -ForegroundColor Green
