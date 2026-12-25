@echo off
title AI Career Mentor - Backend (8000) & Frontend (3000)
cd /d "%~dp0"
echo ====================================================
echo   AI Career Mentor - Separated Backend + Frontend
echo ====================================================
echo.

if exist .venv\Scripts\python.exe (
    .\.venv\Scripts\python.exe -c "import os; from pathlib import Path; env={}; p=Path('frontend/.env'); [env.update({k.strip():v.strip().strip('\"\'')}) for l in (p.read_text().splitlines() if p.exists() else []) if l.strip() and not l.strip().startswith('#') and '=' in l for k,v in [l.split('=',1)]]; Path('frontend/config.js').write_text(f'window.APP_CONFIG = {{\n  BACKEND_URL: \"{env.get(\"BACKEND_URL\",\"\")}\",\n  LOCAL_BACKEND_URL: \"{env.get(\"LOCAL_BACKEND_URL\",\"http://localhost:8000\")}\"\n}};\n')"
) else (
    where node >nul 2>nul && node frontend\scripts\generate-config.js
)

if exist .venv\Scripts\uvicorn.exe (
    echo Starting FastAPI Backend on http://localhost:8000 ...
    start "AI Career Mentor Backend" cmd /k "cd /d ""%~dp0backend"" && ..\.venv\Scripts\uvicorn.exe server:app --host 0.0.0.0 --port 8000 --reload"
) else (
    echo Starting FastAPI Backend on http://localhost:8000 ...
    start "AI Career Mentor Backend" cmd /k "cd /d ""%~dp0backend"" && uvicorn server:app --host 0.0.0.0 --port 8000 --reload"
)

if exist .venv\Scripts\python.exe (
    echo Starting Static Frontend on http://localhost:3000 ...
    start "AI Career Mentor Frontend" cmd /k "cd /d ""%~dp0frontend"" && ..\.venv\Scripts\python.exe -m http.server 3000"
) else (
    echo Starting Static Frontend on http://localhost:3000 ...
    start "AI Career Mentor Frontend" cmd /k "cd /d ""%~dp0frontend"" && python -m http.server 3000"
)

echo.
echo Backend API:  http://localhost:8000
echo Frontend App: http://localhost:3000
pause
