@echo off
setlocal
title Server - YOLO Object Detection Web Studio
cd /d "%~dp0"

echo ==========================================================
echo   Menjalankan YOLO Object Detection Web Studio...
echo ==========================================================
echo.

if not exist "app.py" goto :ERR_NOT_EXTRACTED

if exist ".venv\Scripts\python.exe" goto :USE_VENV

:: Cek apakah lingkungan Python global / Conda aktif sudah memiliki paket yang dibutuhkan
python -c "import flask, ultralytics, cv2" >nul 2>&1
if not errorlevel 1 goto :USE_GLOBAL_PY

echo [INFO] Virtual environment .venv belum terpasang.
echo        Menjalankan setup.bat terlebih dahulu...
echo.
call "%~dp0setup.bat"
if not exist ".venv\Scripts\python.exe" goto :END_FAIL

:USE_VENV
set "RUN_PY=.venv\Scripts\python.exe"
goto :START_APP

:USE_GLOBAL_PY
set "RUN_PY=python"
goto :START_APP

:START_APP
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:5000"
"%RUN_PY%" "app.py"
echo.
pause
exit /b 0

:ERR_NOT_EXTRACTED
echo [ERROR] File app.py tidak ditemukan!
echo Harap Extract / Unzip seluruh folder terlebih dahulu sebelum menjalankan run.bat.
echo.
pause
exit /b 1

:END_FAIL
echo.
echo [ERROR] Aplikasi belum dapat dijalankan karena proses setup belum selesai.
pause
exit /b 1
