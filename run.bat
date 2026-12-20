@echo off
setlocal
title Server - YOLO Object Detection Web Studio
cd /d "%~dp0"

echo ==========================================================
echo   Menjalankan YOLO Object Detection Web Studio...
echo ==========================================================
echo.

if not exist "app.py" goto :ERR_NOT_EXTRACTED

:: 1. Gunakan .venv HANYA JIKA modul cv2, flask, dan ultralytics benar-benar sudah lengkap di dalamnya
if not exist ".venv\Scripts\python.exe" goto :CHECK_EXISTING_ENV
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :USE_VENV
echo [INFO] Environment .venv ditemukan tetapi paketnya belum lengkap (mis. cv2 belum ada).
echo        Mencari environment Python lain di laptop ini...
echo.

:CHECK_EXISTING_ENV
:: 2. Cek apakah Python aktif (Global / Conda) sudah punya semua paket tanpa perlu download ulang
python -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :USE_STD_PY

py -3.12 -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :USE_PY312

py -3.11 -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :USE_PY311

py -3.10 -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :USE_PY310

:: 3. Jika belum lengkap, jalankan setup.bat pintar (otomatis mewarisi OpenCV yang sudah ada!)
echo [INFO] Melengkapi paket yang dibutuhkan melalui setup.bat...
echo.
call "%~dp0setup.bat"
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics" >nul 2>&1
if errorlevel 1 goto :END_FAIL

:USE_VENV
set "RUN_PY=.venv\Scripts\python.exe"
goto :START_APP

:USE_STD_PY
set "RUN_PY=python"
goto :START_APP

:USE_PY312
set "RUN_PY=py -3.12"
goto :START_APP

:USE_PY311
set "RUN_PY=py -3.11"
goto :START_APP

:USE_PY310
set "RUN_PY=py -3.10"
goto :START_APP

:START_APP
echo Menggunakan Python: %RUN_PY%
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:5000"
%RUN_PY% "app.py"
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
echo [ERROR] Paket Python (cv2 / ultralytics / flask) belum terpasang sepenuhnya.
pause
exit /b 1
