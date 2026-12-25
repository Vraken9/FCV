@echo off
setlocal
title Setup - YOLO Object Detection Web Studio
cd /d "%~dp0"

echo ==========================================================
echo   Instalasi Pintar - YOLO Object Detection Web Studio
echo ==========================================================
echo Lokasi folder: "%CD%"
echo.

if not exist "requirements.txt" goto :ERR_NOT_EXTRACTED
if not exist "app.py" goto :ERR_NOT_EXTRACTED

set "PY_CMD="
set "REUSE_FLAG="

:: CATATAN TEKNIS WINDOWS CMD:
:: Launcher "py" terbaru (Python Install Manager) mengembalikan exit code NEGATIF saat versi tidak ditemukan,
:: sehingga "if not errorlevel 1" akan salah menganggapnya sukses.
:: Karena itu, kita memvalidasi output token "__PYOK__" / "__CVOK__" secara langsung via findstr.

:: =========================================================================
:: PRIORITAS 1: Cari Python yang SUDAH punya OpenCV (cv2) -> Hemat Kuota!
:: =========================================================================
python -c "import sys, cv2; assert sys.version_info >= (3, 9); print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_STD_PY

py -3 -c "import sys, cv2; assert sys.version_info >= (3, 9); print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_PY3

py -3.12 -c "import cv2; print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_PY312

py -3.11 -c "import cv2; print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_PY311

py -3.10 -c "import cv2; print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_PY310

py -3.13 -c "import cv2; print('__CV' + 'OK__')" 2>nul | findstr "__CVOK__" >nul
if %ERRORLEVEL% EQU 0 goto :REUSE_PY313

:: =========================================================================
:: PRIORITAS 2: Cari Python 64-bit yang benar-benar terinstal (Fresh Setup)
:: =========================================================================
py -3.12 -c "import sys, struct; assert struct.calcsize('P')*8 == 64; print('__PY' + 'OK__')" 2>nul | findstr "__PYOK__" >nul
if %ERRORLEVEL% EQU 0 goto :FRESH_PY312

py -3.11 -c "import sys, struct; assert struct.calcsize('P')*8 == 64; print('__PY' + 'OK__')" 2>nul | findstr "__PYOK__" >nul
if %ERRORLEVEL% EQU 0 goto :FRESH_PY311

py -3.10 -c "import sys, struct; assert struct.calcsize('P')*8 == 64; print('__PY' + 'OK__')" 2>nul | findstr "__PYOK__" >nul
if %ERRORLEVEL% EQU 0 goto :FRESH_PY310

python -c "import sys; assert sys.version_info >= (3, 9); print('__PY' + 'OK__')" 2>nul | findstr "__PYOK__" >nul
if %ERRORLEVEL% EQU 0 goto :FRESH_STD_PY

py -3 -c "import sys; assert sys.version_info >= (3, 9); print('__PY' + 'OK__')" 2>nul | findstr "__PYOK__" >nul
if %ERRORLEVEL% EQU 0 goto :FRESH_PY3

goto :ERR_NO_PYTHON

:REUSE_STD_PY
set "PY_CMD=python"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:REUSE_PY3
set "PY_CMD=py -3"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:REUSE_PY312
set "PY_CMD=py -3.12"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:REUSE_PY311
set "PY_CMD=py -3.11"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:REUSE_PY310
set "PY_CMD=py -3.10"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:REUSE_PY313
set "PY_CMD=py -3.13"
set "REUSE_FLAG=--system-site-packages"
goto :FOUND_PYTHON

:FRESH_PY312
set "PY_CMD=py -3.12"
goto :FOUND_PYTHON

:FRESH_PY311
set "PY_CMD=py -3.11"
goto :FOUND_PYTHON

:FRESH_PY310
set "PY_CMD=py -3.10"
goto :FOUND_PYTHON

:FRESH_STD_PY
set "PY_CMD=python"
goto :FOUND_PYTHON

:FRESH_PY3
set "PY_CMD=py -3"
goto :FOUND_PYTHON

:FOUND_PYTHON
echo [1/4] Interpreter Python yang terdeteksi valid: %PY_CMD%
%PY_CMD% --version
if defined REUSE_FLAG echo       [HEMAT KUOTA] OpenCV sudah ada di Python ini! Mewarisi paket...
echo.

:: Cek apakah .venv sudah ada dan benar-benar berfungsi
if not exist ".venv\Scripts\python.exe" goto :CREATE_VENV
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__')" 2>nul | findstr "__ALLOK__" >nul
if %ERRORLEVEL% EQU 0 goto :VENV_COMPLETE

echo [INFO] Folder .venv lama belum lengkap. Membangun ulang .venv...
rmdir /s /q ".venv" >nul 2>&1

:CREATE_VENV
echo [2/4] Menyiapkan Virtual Environment .venv %REUSE_FLAG% ...
%PY_CMD% -m venv ".venv" %REUSE_FLAG%
if %ERRORLEVEL% NEQ 0 goto :ERR_VENV

".venv\Scripts\python.exe" -c "print('__VENV' + 'OK__')" 2>nul | findstr "__VENVOK__" >nul
if %ERRORLEVEL% NEQ 0 goto :ERR_VENV
goto :INSTALL_DEPS

:VENV_COMPLETE
echo [2/4] Virtual Environment .venv sudah lengkap.

:INSTALL_DEPS
echo.
echo [3/4] Memeriksa dan menginstal paket dari requirements.txt...
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"
if %ERRORLEVEL% NEQ 0 goto :ERR_PIP

echo.
echo [4/4] Memverifikasi modul Flask, OpenCV, dan Ultralytics YOLO...
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics; print('__ALL' + 'OK__', cv2.__version__)" | findstr "__ALLOK__"
if %ERRORLEVEL% NEQ 0 goto :ERR_VERIFY

if not exist "model" mkdir "model"

echo.
echo ==========================================================
echo   INSTALASI BERHASIL DAN TERVERIFIKASI!
echo   1. Taruh file model .pt Anda di dalam folder: model\
echo   2. Klik 2x file "run.bat" untuk menjalankan aplikasi.
echo ==========================================================
echo.
pause
exit /b 0

:ERR_NOT_EXTRACTED
echo [ERROR] File requirements.txt atau app.py tidak ditemukan!
echo Harap Extract / Unzip seluruh folder terlebih dahulu sebelum klik setup.bat.
echo.
pause
exit /b 1

:ERR_NO_PYTHON
echo [ERROR] Runtime Python 3.9 - 3.13 yang aktif belum ditemukan di laptop ini!
echo.
echo Daftar runtime Python di laptop ini (jika memakai Python Install Manager):
py list 2>nul
echo.
echo SOLUSI CEPAT:
echo   - Jika perintah "py" sudah ada di laptop ini, buka CMD lalu ketik:
echo       py install 3.12
echo     Setelah selesai, klik 2x lagi setup.bat ini.
echo   - Atau unduh installer Python 3.12 (64-bit) dari https://www.python.org/downloads/
echo     dan centang "Add python.exe to PATH".
echo.
pause
exit /b 1

:ERR_VENV
echo.
echo [ERROR] Gagal membuat Virtual Environment .venv menggunakan "%PY_CMD%".
echo Jika Anda memakai Python Install Manager baru, buka CMD dan jalankan:
echo   py install 3.12
echo Lalu jalankan ulang setup.bat.
echo.
pause
exit /b 1

:ERR_PIP
echo.
echo [ERROR] Gagal mengunduh/memasang paket dari requirements.txt.
echo Pastikan internet stabil. Jika laptop menggunakan Python 3.14 yang terlalu baru,
echo jalankan "py install 3.12" di CMD agar menggunakan Python 3.12 yang stabil.
echo.
pause
exit /b 1

:ERR_VERIFY
echo.
echo [ERROR] Modul flask / cv2 / ultralytics gagal dimuat.
echo Jika muncul error DLL di Windows, instal Microsoft Visual C++ Redistributable x64:
echo https://aka.ms/vs/17/release/vc_redist.x64.exe
echo.
pause
exit /b 1
