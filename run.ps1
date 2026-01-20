# AI Work Logger Run Script (PowerShell)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "AI Work Logger" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check virtual environment
if (-not (Test-Path "myenv")) {
    Write-Host "ERROR: Virtual environment not found." -ForegroundColor Red
    Write-Host "Please run setup.ps1 first." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "How to run:" -ForegroundColor Yellow
    Write-Host "  .\setup.ps1" -ForegroundColor Gray
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check .env file
if (-not (Test-Path ".env")) {
    Write-Host "ERROR: .env file not found." -ForegroundColor Red
    Write-Host "Please copy .env.example and set your GOOGLE_API_KEY." -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check API key
$envContent = Get-Content ".env" -Raw
if ($envContent -match "your_api_key_here") {
    Write-Host "WARNING: API key may not be set." -ForegroundColor Yellow
    Write-Host "Please check GOOGLE_API_KEY in .env file." -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "Continue anyway? (y/n)"
    if ($continue -ne "y") {
        exit 0
    }
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow

if (Test-Path "myenv\Scripts\Activate.ps1") {
    & ".\myenv\Scripts\Activate.ps1"
    Write-Host "Starting application..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host ""
    python main.py
} elseif (Test-Path "myenv\bin\Activate.ps1") {
    & ".\myenv\bin\Activate.ps1"
    Write-Host "Starting application..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host ""
    & "myenv\bin\python.exe" main.py
} else {
    Write-Host "ERROR: Activation script not found." -ForegroundColor Red
    Write-Host "Virtual environment may not be set up correctly." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Read-Host "Press Enter to exit"
