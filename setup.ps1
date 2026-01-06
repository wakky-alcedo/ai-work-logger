# AI Work Logger Setup Script (PowerShell)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "AI Work Logger Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "[1/4] Checking Python version..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Success: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python not found." -ForegroundColor Red
    Write-Host "Please install Python 3.10 or later." -ForegroundColor Red
    Write-Host "https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[2/4] Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "myenv") {
    Write-Host "Success: Virtual environment already exists." -ForegroundColor Green
} else {
    python -m venv myenv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment." -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "Success: Virtual environment created." -ForegroundColor Green
}

Write-Host ""
Write-Host "[3/4] Installing dependencies..." -ForegroundColor Yellow
Write-Host "(This may take a few minutes)" -ForegroundColor Gray

# Activate virtual environment and install
& "myenv\Scripts\Activate.ps1"
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Success: Dependencies installed." -ForegroundColor Green

Write-Host ""
Write-Host "[4/4] Checking .env file..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Write-Host ".env file not found." -ForegroundColor Yellow
    Write-Host "Copying .env.example to .env..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "Success: .env file created." -ForegroundColor Green
    Write-Host ""
    Write-Host "WARNING: Please set your GOOGLE_API_KEY!" -ForegroundColor Yellow
} else {
    Write-Host "Success: .env file exists." -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Setup completed!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file and set your API key" -ForegroundColor White
Write-Host "   notepad .env" -ForegroundColor Gray
Write-Host "2. Start the application" -ForegroundColor White
Write-Host "   .\run.ps1" -ForegroundColor Gray
Write-Host ""

Read-Host "Press Enter to exit"
