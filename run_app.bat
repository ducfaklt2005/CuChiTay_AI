@echo off
chcp 65001 >nul
title AI Gesture Media Controller - YOLOv8
echo =======================================================
echo    DANG KHOI DONG AI GESTURE MEDIA CONTROLLER...
echo =======================================================
cd /d "%~dp0"

if exist ".\venv\Scripts\python.exe" (
    call .\venv\Scripts\activate
    python main.py
) else (
    python main.py
)

if %errorlevel% neq 0 (
    echo.
    echo [LOI] Ung dung bi dong dot ngot. Vui long kiem tra thong bao loi o tren.
    pause
)
