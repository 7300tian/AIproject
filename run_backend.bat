@echo off
cd /d "%~dp0\backend"
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
