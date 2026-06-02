# One-time local setup (mirrors Docker: env + install dependencies)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$VenvPython = Join-Path $Backend ".venv\Scripts\python.exe"

Set-Location $Root

Write-Host "Step 1/4: Ensure .env exists"
& "$PSScriptRoot\setup-env.ps1"

Write-Host "Step 2/4: Create Python virtualenv and install backend packages"
Set-Location $Backend
if (-not (Test-Path $VenvPython)) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -m venv .venv
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        python -m venv .venv
    } else {
        Write-Error "Python not found. Install Python 3.12+ or use Docker: .\scripts\docker-up.ps1"
        exit 1
    }
}
& $VenvPython -m pip install --upgrade pip -q
& $VenvPython -m pip install -r requirements.txt -q
Write-Host "Backend dependencies installed."

Write-Host "Step 3/4: Install frontend packages"
Set-Location $Frontend
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "npm not found. Install Node.js 20+ or use Docker: .\scripts\docker-up.ps1"
    exit 1
}
npm install
Write-Host "Frontend dependencies installed."

Write-Host "Step 4/4: Verify backend import"
Set-Location $Backend
& $VenvPython -c "from app.main import app; print('Backend OK')"

Write-Host ""
Write-Host "Setup complete. Start the app with: .\scripts\local-start.ps1"
Write-Host "  API:  http://localhost:8000"
Write-Host "  UI:   http://localhost:5173"
