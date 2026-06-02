$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$VenvPython = Join-Path $Backend ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Error "Backend venv missing. Run: .\scripts\local-setup.ps1"
    exit 1
}

Set-Location $Backend
Write-Host "API running at http://localhost:8000 (Ctrl+C to stop)"
& $VenvPython -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
