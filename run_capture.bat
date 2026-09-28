@echo off
chcp 65001 >nul
echo ========================================================
echo   KHỞI ĐỘNG CÔNG CỤ CHỤP DATASET CỬ CHỈ TAY TỰ ĐỘNG
echo ========================================================
cd /d "%~dp0"
call .\venv\Scripts\activate
python capture_dataset.py
pause
