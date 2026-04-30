@echo off
cd /d "%~dp0"
start "Backend API" cmd /k "cd /d "%~dp0\backend" && python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000"
start "Client UI" cmd /k "cd /d "%~dp0\client" && python -m http.server 5500"
