@echo off
echo ====================================
echo   JobLens
echo ====================================
echo Starting backend (FastAPI)...
start "Backend - FastAPI" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak > nul

echo Starting frontend (React)...
start "Frontend - React" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Both servers are starting...
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:5173
echo  API Docs: http://localhost:8000/docs
echo.
timeout /t 5 /nobreak > nul
start http://localhost:5173
