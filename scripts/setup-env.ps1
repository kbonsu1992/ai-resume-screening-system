# Creates .env from .env.example if missing (project root)
$Root = Split-Path -Parent $PSScriptRoot

$envFile = Join-Path $Root ".env"
$example = Join-Path $Root ".env.example"

if (-not (Test-Path $example)) {
    Write-Error ".env.example not found at $Root"
    exit 1
}

if (Test-Path $envFile) {
    Write-Host ".env already exists at $envFile"
} else {
    Copy-Item $example $envFile
    Write-Host "Created .env from .env.example"
    Write-Host "Edit $envFile to set SMTP_* and OPENAI_API_KEY before sending emails or using AI."
}
