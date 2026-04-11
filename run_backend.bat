@echo off
REM Backend startup script for Corpus Mind Weave
REM Ensures MongoDB is running and starts FastAPI server

echo.
echo ========================================
echo Corpus Mind Weave - Backend Startup
echo ========================================
echo.

REM Check if MongoDB is running
echo [1/3] Checking MongoDB connection...
python -c "from backend.db import get_mongo_client; get_mongo_client(); print('✓ MongoDB is running')" >nul 2>&1

if %errorlevel% neq 0 (
    echo ✗ MongoDB is NOT running!
    echo Please start MongoDB first:
    echo   mongod
    echo.
    pause
    exit /b 1
)

echo [2/3] MongoDB connection verified
echo.

REM Start FastAPI backend
echo [3/3] Starting FastAPI backend...
echo.
echo Backend running at: http://127.0.0.1:8000
echo API docs at: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop
echo.

python backend/app.py

pause
