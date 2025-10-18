# Start IPL Fantasy Team Recommender App# Start IPL Fantasy Team Recommender App

# Run this script from the project root# Run this script from the project root



Write-Host "🏏 Starting IPL Fantasy Team Recommender..." -ForegroundColor GreenWrite-Host "🏏 Starting IPL Fantasy Team Recommender..." -ForegroundColor Green

Write-Host ""Write-Host ""



# Get project root directory (parent of scripts folder)# Get project root directory (parent of scripts folder)

$scriptPath = $PSScriptRoot$scriptPath = $PSScriptRoot

$projectRoot = Split-Path -Parent $scriptPath$projectRoot = Split-Path -Parent $scriptPath



# Check if virtual environment exists# Check if virtual environment exists

$venvPath = Join-Path $projectRoot ".venv\Scripts\python.exe"$venvPath = Join-Path $projectRoot ".venv\Scripts\python.exe"



if (-Not (Test-Path $venvPath)) {if (-Not (Test-Path $venvPath)) {

    Write-Host "❌ Virtual environment not found at $venvPath" -ForegroundColor Red    Write-Host "❌ Virtual environment not found at $venvPath" -ForegroundColor Red

    Write-Host "Please create a virtual environment first." -ForegroundColor Yellow    Write-Host "Please create a virtual environment first." -ForegroundColor Yellow

    Write-Host "Run: python -m venv .venv" -ForegroundColor Cyan    Write-Host "Run: python -m venv .venv" -ForegroundColor Cyan

    exit 1    exit 1

}}



Write-Host "✓ Using Python: $venvPath" -ForegroundColor GreenWrite-Host "✓ Using Python: $venvPath" -ForegroundColor Green



# Change to project directory# Change to project directory

Set-Location $projectRootSet-Location $projectRoot



Write-Host "✓ Working directory: $(Get-Location)" -ForegroundColor GreenWrite-Host "✓ Working directory: $(Get-Location)" -ForegroundColor Green



# Check if critical packages are installed# Check if critical packages are installed

Write-Host ""Write-Host ""

Write-Host "📦 Checking dependencies..." -ForegroundColor CyanWrite-Host "📦 Checking dependencies..." -ForegroundColor Cyan



$checkPackages = @("pandas", "numpy", "lightgbm", "streamlit", "pulp", "matplotlib")$checkPackages = @("pandas", "numpy", "lightgbm", "streamlit", "pulp", "matplotlib")

$missingPackages = @()$missingPackages = @()



foreach ($package in $checkPackages) {foreach ($package in $checkPackages) {

    $result = & $venvPath -c "import $package" 2>&1    $result = & $venvPath -c "import $package" 2>&1

    if ($LASTEXITCODE -ne 0) {    if ($LASTEXITCODE -ne 0) {

        $missingPackages += $package        $missingPackages += $package

    }    }

}}



if ($missingPackages.Count -gt 0) {if ($missingPackages.Count -gt 0) {

    Write-Host "⚠️  Missing packages detected: $($missingPackages -join ', ')" -ForegroundColor Yellow    Write-Host "⚠️  Missing packages detected: $($missingPackages -join ', ')" -ForegroundColor Yellow

    Write-Host "📦 Installing missing packages from requirements.txt..." -ForegroundColor Cyan    Write-Host "📦 Installing missing packages from requirements.txt..." -ForegroundColor Cyan

    & $venvPath -m pip install -r requirements.txt    & $venvPath -m pip install -r requirements.txt

    Write-Host "✓ Packages installed!" -ForegroundColor Green    Write-Host "✓ Packages installed!" -ForegroundColor Green

} else {} else {

    Write-Host "✓ All dependencies are installed" -ForegroundColor Green    Write-Host "✓ All dependencies are installed" -ForegroundColor Green

}}



Write-Host ""Write-Host ""

Write-Host "🚀 Launching Streamlit app..." -ForegroundColor CyanWrite-Host "🚀 Launching Streamlit app..." -ForegroundColor Cyan

Write-Host "   The app will open in your browser at http://localhost:8501" -ForegroundColor CyanWrite-Host "   The app will open in your browser at http://localhost:8501" -ForegroundColor Cyan

Write-Host ""Write-Host ""

Write-Host "   Press Ctrl+C to stop the server" -ForegroundColor YellowWrite-Host "   Press Ctrl+C to stop the server" -ForegroundColor Yellow

Write-Host ""Write-Host ""

Write-Host "Using Python: $venvPath" -ForegroundColor CyanWrite-Host "Using Python: $venvPath" -ForegroundColor Cyan

Write-Host ""Write-Host ""



# Run Streamlit from project root using FULL PATH to avoid ambiguity# Run Streamlit from project root using FULL PATH to avoid ambiguity

& $venvPath -m streamlit run src/frontend/app.py& $venvPath -m streamlit run src/frontend/app.py

