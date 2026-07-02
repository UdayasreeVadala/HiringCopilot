@echo off
echo Starting AI Hiring Intelligence Platform...

set "PY_CMD=%CD%\.venv\Scripts\python.exe"

"%PY_CMD%" -c "print('venv ok')" >nul 2>nul
if errorlevel 1 (
    echo Project virtualenv launcher is unavailable.
    echo Recreate .venv with Python 3.10+ and reinstall requirements.txt.
    pause
    exit /b 1
)

start "FastAPI Backend" cmd /k ""%PY_CMD%" -m uvicorn backend.main:app --reload --port 8000"
start "Streamlit Frontend" cmd /k ""%PY_CMD%" -m streamlit run frontend/app.py --server.port 8501"
echo Both FastAPI backend (port 8000) and Streamlit frontend (port 8501) have been launched in background.
echo Press any key to exit this launch script.
pause
