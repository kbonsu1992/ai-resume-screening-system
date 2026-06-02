$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Frontend = Join-Path $Root "frontend"

if (-not (Test-Path (Join-Path $Frontend "node_modules"))) {
    Write-Error "Frontend not installed. Run: .\scripts\local-setup.ps1"
    exit 1
}

Set-Location $Frontend
Write-Host "UI running at http://localhost:5173 (Ctrl+C to stop)"
npm run dev
