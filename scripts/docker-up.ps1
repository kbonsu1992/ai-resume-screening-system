# Same steps as README Docker section: env file -> build -> run
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Set-Location $Root

Write-Host "Step 1/3: Ensure .env exists"
& "$PSScriptRoot\setup-env.ps1"

Write-Host "Step 2/3: Build images"
docker compose build

Write-Host "Step 3/3: Start stack (frontend http://localhost:8080)"
docker compose up
