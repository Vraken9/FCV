@echo off
setlocal
title Server - YOLO Object Detection Web Studio
cd /d "%~dp0"

echo ==========================================================
echo   Menjalankan YOLO Object Detection Web Studio...
echo ==========================================================
echo.

if not exist "app.py" goto :ERR_NOT_EXTRACTED

:: 1. Gunakan .venv HANYA JIKA modul flask, cv2, dan ultralytics terbukti menghasilkan output valid
if not exist ".venv\Scripts\python.exe" goto :CHECK_EXISTING_ENV
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_VENV
echo [INFO] Folder .venv ditemukan tetapi paket di dalamnya belum lengkap.
echo        Mencari runtime Python lain yang sudah lengkap di laptop ini...
echo.

:CHECK_EXISTING_ENV
:: 2. Cek apakah Python aktif (Global / Conda / py launcher) sudah memiliki paket lengkap
python -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_STD_PY

py -3 -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_PY3

py -3.12 -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_PY312

py -3.11 -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_PY311

py -3.10 -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_PY310

py -3.13 -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :USE_PY313

:: 3. Jalankan setup.bat untuk melengkapi paket
echo [INFO] Menjalankan setup.bat untuk menyiapkan paket yang dibutuhkan...
echo.
call "%~dp0setup.bat"
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% NEQ 0 goto :END_FAIL

:USE_VENV
set "RUN_PY=.venv\Scripts\python.exe"
goto :START_APP

:USE_STD_PY
set "RUN_PY=python"
goto :START_APP

:USE_PY3
set "RUN_PY=py -3"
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

:USE_PY313
set "RUN_PY=py -3.13"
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
echo [ERROR] Aplikasi belum dapat dijalankan karena paket Python belum lengkap.
pause
exit /b 1
