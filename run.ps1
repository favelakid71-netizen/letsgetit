# letsgetit - PowerShell Runner for Windows
# Usage: .\run.ps1

$ErrorActionPreference = "Stop"

# Check for Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Python not found. Please install Python 3.7+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Check if requirements are installed
Write-Host "🔍 Checking dependencies..." -ForegroundColor Cyan
python -c "import requests, colorama" -ErrorAction SilentlyContinue

if ($LASTEXITCODE -ne 0) {
    Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
    python -m pip install -q -r "$scriptDir\requirements.txt"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
}

Write-Host "✅ Dependencies ready" -ForegroundColor Green
Write-Host ""

# Run the main tool
Write-Host "🚀 Starting letsgetit..." -ForegroundColor Cyan
Write-Host ""

python "$scriptDir\letsgetit.py"
