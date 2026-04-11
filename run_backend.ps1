#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Starts the Corpus Mind Weave backend server
.DESCRIPTION
    Verifies MongoDB connection and starts the FastAPI backend
#>

Write-Host ""
Write-Host "========================================"
Write-Host "Corpus Mind Weave - Backend Startup"
Write-Host "========================================"
Write-Host ""

# Check MongoDB
Write-Host "[1/3] Checking MongoDB connection..."
$mongoReady = python -c "from backend.db import get_mongo_client; get_mongo_client(); print('ready')" 2>$null

if ($mongoReady -ne "ready") {
    Write-Host "✗ MongoDB is NOT running!" -ForegroundColor Red
    Write-Host "Please start MongoDB first:" -ForegroundColor Yellow
    Write-Host "  mongod" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ MongoDB connection verified" -ForegroundColor Green
Write-Host ""

# Start backend
Write-Host "[3/3] Starting FastAPI backend..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend running at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API docs at: http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

python backend/app.py
