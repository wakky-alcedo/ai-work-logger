# AI Work Logger Setup Script (PowerShell)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "AI Work Logger Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "[1/5] Checking Python version..." -ForegroundColor Yellow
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
Write-Host "[2/5] Checking/Installing uv..." -ForegroundColor Yellow
$uvInstalled = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uvInstalled) {
    Write-Host "Installing uv (fast Python package installer)..." -ForegroundColor Gray
    try {
        irm https://astral.sh/uv/install.ps1 | iex
        # PATH を更新
        $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
        Write-Host "Success: uv installed." -ForegroundColor Green
    } catch {
        Write-Host "Warning: Could not install uv, falling back to pip." -ForegroundColor Yellow
    }
} else {
    Write-Host "Success: uv is already installed." -ForegroundColor Green
}

# uv が PATH にない場合は追加
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    $uvPath = "$env:USERPROFILE\.local\bin"
    if (Test-Path "$uvPath\uv.exe") {
        $env:Path = "$uvPath;$env:Path"
    }
}

Write-Host ""
Write-Host "[3/5] Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "myenv") {
    Write-Host "Success: Virtual environment already exists." -ForegroundColor Green
} else {
    $uvCmd = Get-Command uv -ErrorAction SilentlyContinue
    if ($uvCmd) {
        uv venv myenv
    } else {
        python -m venv myenv
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment." -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "Success: Virtual environment created." -ForegroundColor Green
}

Write-Host ""
Write-Host "[4/5] Installing dependencies..." -ForegroundColor Yellow
Write-Host "(This may take a few minutes)" -ForegroundColor Gray

$uvCmd = Get-Command uv -ErrorAction SilentlyContinue

# Install using uv (faster) or pip (fallback)
if (Test-Path "myenv\Scripts\Activate.ps1") {
    & ".\myenv\Scripts\Activate.ps1"
    if ($uvCmd) {
        Write-Host "Using uv for fast installation..." -ForegroundColor Gray
        uv pip install -r requirements.txt
    } else {
        python -m pip install --upgrade pip --quiet
        pip install -r requirements.txt
    }
} elseif (Test-Path "myenv\bin\Activate.ps1") {
    & ".\myenv\bin\Activate.ps1"
    if ($uvCmd) {
        Write-Host "Using uv for fast installation..." -ForegroundColor Gray
        uv pip install -r requirements.txt
    } else {
        & "myenv\bin\python.exe" -m pip install --upgrade pip --quiet
        & "myenv\bin\pip.exe" install -r requirements.txt
    }
} else {
    Write-Host "ERROR: Activation script not found." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "Success: Dependencies installed." -ForegroundColor Green

Write-Host ""
Write-Host "[5/5] Checking .env file..." -ForegroundColor Yellow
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
