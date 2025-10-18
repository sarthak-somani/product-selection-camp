# Install all dependencies for IPL Fantasy Team Recommender
# Run this once after setting up the project

Write-Host "📦 Installing IPL Fantasy Team Recommender Dependencies" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
Write-Host ""

# Get project root directory (parent of scripts folder)
$scriptPath = $PSScriptRoot
$projectRoot = Split-Path -Parent $scriptPath

# Check if virtual environment exists
$venvPath = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-Not (Test-Path $venvPath)) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create a virtual environment first:" -ForegroundColor Yellow
    Write-Host "  cd '$projectRoot'" -ForegroundColor Cyan
    Write-Host "  python -m venv .venv" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host "✓ Found virtual environment: $venvPath" -ForegroundColor Green
Write-Host ""

# Change to project directory
Set-Location $projectRoot

# Upgrade pip first
Write-Host "📦 Upgrading pip..." -ForegroundColor Cyan
& $venvPath -m pip install --upgrade pip

Write-Host ""
Write-Host "📦 Installing all packages from requirements.txt..." -ForegroundColor Cyan
Write-Host ""

# Install all requirements
& $venvPath -m pip install -r requirements.txt

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "✅ Installation Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "You can now start the app with:" -ForegroundColor Cyan
Write-Host "  .\start_app.ps1" -ForegroundColor Yellow
Write-Host ""
Write-Host "Or double-click: start_app.bat" -ForegroundColor Yellow
Write-Host ""
