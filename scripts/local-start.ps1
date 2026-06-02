# Start backend + frontend in separate terminals (same services as Docker, different ports)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$VenvPython = Join-Path $Root "backend\.venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "First-time setup required."
    & "$PSScriptRoot\local-setup.ps1"
}

& "$PSScriptRoot\setup-env.ps1"

Write-Host "Starting backend and frontend..."
Write-Host ""
Write-Host "  API:  http://localhost:8000/health"
Write-Host "  UI:   http://localhost:5173"
Write-Host ""
Write-Host "Close each terminal window to stop that service."
Write-Host ""

$shell = if (Get-Command pwsh -ErrorAction SilentlyContinue) { "pwsh" } else { "powershell" }

Start-Process $shell -ArgumentList "-NoExit", "-File", (Join-Path $PSScriptRoot "local-backend.ps1")
Start-Sleep -Seconds 2
Start-Process $shell -ArgumentList "-NoExit", "-File", (Join-Path $PSScriptRoot "local-frontend.ps1")
