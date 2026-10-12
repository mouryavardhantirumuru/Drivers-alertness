@echo off
title Driver Alertness & Fatigue Monitoring System
cls
echo ======================================================================
echo           DRIVER ALERTNESS & FATIGUE MONITORING SYSTEM
echo           Computer Vision & Real-Time AI Mini-Project
echo ======================================================================
echo.
echo Checking Python environment...
python --version
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    pause
    exit /b
)

echo.
echo Launching Driver Alertness Monitoring System...
echo Press 'q' or ESC on the video window to safely exit.
echo.
python main.py %*

echo.
echo Application session ended.
pause
