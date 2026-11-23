# CyberSentinel AI Launch Script
# An Agentic AI-Based Framework for Cybersecurity Risk Analysis
# BTech CSE Major Project

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  CYBERSENTINEL AI: AGENTIC CYBERSECURITY RISK ANALYZER  " -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Cyan

$BackendPython = "$PSScriptRoot\backend\venv\Scripts\python.exe"

if (-not (Test-Path $BackendPython)) {
    Write-Host "[!] Virtual environment not detected at backend\venv." -ForegroundColor Red
    Write-Host "    Please ensure Python 3.12 is installed and dependencies installed." -ForegroundColor Yellow
    exit 1
}

Write-Host "[+] Launching FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Green
$backendJob = Start-Process -FilePath $BackendPython -ArgumentList "-m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000" -PassThru -NoNewWindow

Start-Sleep -Seconds 2

Write-Host "[+] Launching Vite React Frontend on http://localhost:5173 ..." -ForegroundColor Green
Set-Location -Path "$PSScriptRoot\frontend"
npm.cmd run dev
