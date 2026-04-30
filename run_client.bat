@echo off
cd /d "%~dp0\client"
python -m http.server 5500
