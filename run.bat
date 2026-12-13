@echo off
setlocal
cd /d "%~dp0"

echo ==========================================================
echo   Menjalankan YOLO Object Detection Web Studio...
echo ==========================================================

if exist ".venv\Scripts\python.exe" (
    set "RUN_PY=.venv\Scripts\python.exe"
    goto :START_APP
)

:: Cek apakah pengguna memakai Conda / Global Python yang sudah terinstal Flask & Ultralytics
python -c "import flask, ultralytics, cv2" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "RUN_PY=python"
    goto :START_APP
)

echo [INFO] Virtual environment belum terpasang. Menjalankan setup.bat terlebih dahulu...
echo.
call "%~dp0setup.bat"
if not exist ".venv\Scripts\python.exe" exit /b 1
set "RUN_PY=.venv\Scripts\python.exe"

:START_APP
:: Buka browser otomatis setelah 3 detik
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:5000"

"%RUN_PY%" "app.py"
pause
