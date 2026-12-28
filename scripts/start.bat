@echo off
REM Ivira Server Startup Script
REM This script starts the Ivira AI Assistant web server

echo ============================================
echo Ivira AI Assistant
echo ============================================

REM Change to the project folder (one level above scripts)
cd /d "%~dp0.."

REM Activate virtual environment
call .venv\Scripts\activate.bat

echo Starting server on http://localhost:8000...
echo Press Ctrl+C to stop the server

REM Start the server
python src\main.py

pause
