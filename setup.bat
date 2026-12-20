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

:: Prioritas 1: Cari Python yang SUDAH memiliki cv2 / ultralytics agar tidak perlu download ulang ratusan MB!
python -c "import sys, cv2; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 goto :REUSE_STD_PY

py -3.12 -c "import cv2" >nul 2>&1
if not errorlevel 1 goto :REUSE_PY312

py -3.11 -c "import cv2" >nul 2>&1
if not errorlevel 1 goto :REUSE_PY311

py -3.10 -c "import cv2" >nul 2>&1
if not errorlevel 1 goto :REUSE_PY310

:: Prioritas 2: Pilih Python 64-bit versi stabil (3.12 / 3.11 / 3.10) untuk kompatibilitas terbaik PyTorch & OpenCV
py -3.12 -c "import sys, struct; assert struct.calcsize('P')*8 == 64" >nul 2>&1
if not errorlevel 1 goto :FRESH_PY312

py -3.11 -c "import sys, struct; assert struct.calcsize('P')*8 == 64" >nul 2>&1
if not errorlevel 1 goto :FRESH_PY311

py -3.10 -c "import sys, struct; assert struct.calcsize('P')*8 == 64" >nul 2>&1
if not errorlevel 1 goto :FRESH_PY310

:: Prioritas 3: Python standar yang tersedia di PATH
python -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 goto :FRESH_STD_PY

py -3 -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 goto :FRESH_PY3

goto :ERR_NO_PYTHON

:REUSE_STD_PY
set "PY_CMD=python"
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
echo [1/4] Interpreter Python yang dipilih: %PY_CMD%
%PY_CMD% --version
if defined REUSE_FLAG echo       [HEMAT KUOTA] OpenCV terdeteksi di laptop ini! Mewarisi paket yang sudah ada...
echo.

:: Jika .venv sudah ada tapi rusak / belum punya cv2, bangun ulang agar mewarisi paket dengan benar
if not exist ".venv\Scripts\python.exe" goto :CREATE_VENV
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics" >nul 2>&1
if not errorlevel 1 goto :VENV_COMPLETE

echo [INFO] Folder .venv sebelumnya belum lengkap. Memperbarui konfigurasi .venv...
rmdir /s /q ".venv" >nul 2>&1

:CREATE_VENV
echo [2/4] Menyiapkan Virtual Environment .venv %REUSE_FLAG% ...
%PY_CMD% -m venv ".venv" %REUSE_FLAG%
if errorlevel 1 goto :ERR_VENV
if not exist ".venv\Scripts\python.exe" goto :ERR_VENV
goto :INSTALL_DEPS

:VENV_COMPLETE
echo [2/4] Virtual Environment .venv sudah ada dan lengkap.

:INSTALL_DEPS
echo.
echo [3/4] Memeriksa dan melengkapi paket yang belum terpasang...
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"
if errorlevel 1 goto :ERR_PIP

echo.
echo [4/4] Memverifikasi modul Flask, OpenCV (cv2), dan Ultralytics YOLO...
".venv\Scripts\python.exe" -c "import flask, cv2, ultralytics; print('      Semua modul terverifikasi OK! OpenCV:', cv2.__version__)"
if errorlevel 1 goto :ERR_VERIFY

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
echo [ERROR] Python versi 3.9 - 3.12 tidak ditemukan di laptop ini!
echo Silakan instal Python 3.11 atau 3.12 (64-bit) dari https://www.python.org/downloads/
echo PENTING: Centang "Add python.exe to PATH" saat instalasi.
echo.
pause
exit /b 1

:ERR_VENV
echo.
echo [ERROR] Gagal membuat Virtual Environment .venv.
pause
exit /b 1

:ERR_PIP
echo.
echo [ERROR] Gagal memasang sebagian paket dari requirements.txt.
echo Catatan: Jika laptop memakai Python 3.13/3.14 terbaru dan gagal mengunduh PyTorch/OpenCV,
echo          disarankan menggunakan Python 3.11 atau 3.12 (64-bit).
echo.
pause
exit /b 1

:ERR_VERIFY
echo.
echo [ERROR] Modul cv2 / ultralytics / flask masih belum terbaca di dalam .venv.
echo Silakan cek pesan error di atas atau jalankan dari Anaconda Prompt jika memakai Conda.
echo.
pause
exit /b 1
