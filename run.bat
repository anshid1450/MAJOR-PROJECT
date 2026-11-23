@echo off
title CyberSentinel AI - Launcher
echo ==========================================================
echo   CYBERSENTINEL AI: AGENTIC CYBERSECURITY RISK ANALYZER
echo ==========================================================

echo Starting FastAPI Backend server on port 8000...
start "CyberSentinel Backend" /B cmd /c "%~dp0backend\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

timeout /t 2 /nobreak >nul

echo Starting Vite React Frontend server on port 5173...
cd /d "%~dp0frontend"
npm.cmd run dev
