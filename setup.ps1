# RecruitAI Setup Script for Windows PowerShell

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  RecruitAI Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "  $pythonVersion" -ForegroundColor Green

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Create .env if not exists
if (-Not (Test-Path ".env")) {
    Write-Host ""
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "  .env file created!" -ForegroundColor Green
    Write-Host ""
    Write-Host "IMPORTANT: Edit .env file and add your API key:" -ForegroundColor Red
    Write-Host "  - For OpenAI: Set OPENAI_API_KEY" -ForegroundColor Red
    Write-Host "  - For Groq: Set GROQ_API_KEY" -ForegroundColor Red
}

# Create necessary directories
Write-Host ""
Write-Host "Creating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "temp_uploads" | Out-Null

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Edit .env file and add your API key" -ForegroundColor White
Write-Host "  2. Run: python run.py" -ForegroundColor White
Write-Host "  3. Open: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "For testing:" -ForegroundColor Yellow
Write-Host "  pytest" -ForegroundColor White
Write-Host ""
