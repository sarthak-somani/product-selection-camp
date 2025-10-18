@echo off
echo.
echo ============================================
echo   IPL Fantasy Team Recommender
echo ============================================
echo.
echo Starting application...
echo.

REM Get the directory where this batch file is located
set "SCRIPT_DIR=%~dp0"
REM Go up one level to get project root
cd /d "%SCRIPT_DIR%\.."

echo Working directory: %CD%
echo Using: %CD%\.venv\Scripts\python.exe
echo.

"%CD%\.venv\Scripts\python.exe" -m streamlit run src/frontend/app.py

pause
