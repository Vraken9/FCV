@echo off
setlocal
title Setup - YOLO Object Detection Web Studio
cd /d "%~dp0"

echo ==========================================================
echo   Instalasi Otomatis - YOLO Object Detection Web Studio
echo ==========================================================
echo Lokasi folder: "%CD%"
echo.

:: Pastikan pengguna sudah melakukan Extract ZIP (bukan klik langsung dari dalam file .zip)
if not exist "requirements.txt" goto :ERR_NOT_EXTRACTED
if not exist "app.py" goto :ERR_NOT_EXTRACTED

set "PY_CMD="

:: 1. Cek Python standar (pastikan bukan alias kosong Microsoft Store)
python -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 goto :USE_STD_PYTHON

:: 2. Fallback ke Windows Python Launcher (py -3)
py -3 -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 goto :USE_PY_LAUNCHER

goto :ERR_NO_PYTHON

:USE_STD_PYTHON
set "PY_CMD=python"
goto :FOUND_PYTHON

:USE_PY_LAUNCHER
set "PY_CMD=py -3"
goto :FOUND_PYTHON

:FOUND_PYTHON
echo [1/3] Python ditemukan:
%PY_CMD% --version
echo.

if exist ".venv\Scripts\python.exe" goto :VENV_EXISTS

echo [2/3] Membuat Virtual Environment baru di folder .venv ...
%PY_CMD% -m venv ".venv"
if errorlevel 1 goto :ERR_VENV
if not exist ".venv\Scripts\python.exe" goto :ERR_VENV
goto :INSTALL_DEPS

:VENV_EXISTS
echo [2/3] Virtual Environment .venv sudah tersedia.

:INSTALL_DEPS
echo.
echo [3/3] Menginstal pustaka Flask, Ultralytics YOLO, dan OpenCV...
echo       Harap tunggu beberapa menit dan pastikan internet tersambung.
echo.

".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"
if errorlevel 1 goto :ERR_PIP

if not exist "model" mkdir "model"

echo.
echo ==========================================================
echo   INSTALASI BERHASIL!
echo   1. Taruh file model .pt Anda di dalam folder: model\
echo   2. Klik 2x file "run.bat" untuk menjalankan aplikasi.
echo ==========================================================
echo.
pause
exit /b 0

:ERR_NOT_EXTRACTED
echo [ERROR] File requirements.txt atau app.py tidak ditemukan!
echo Kemungkinan Anda membuka setup.bat langsung dari dalam file ZIP.
echo.
echo SOLUSI: Klik kanan file ZIP yang diunduh, pilih "Extract All...",
echo         lalu jalankan setup.bat dari folder hasil extract tersebut.
echo.
pause
exit /b 1

:ERR_NO_PYTHON
echo [ERROR] Python versi 3.9 ke atas tidak ditemukan di laptop ini!
echo.
echo SOLUSI:
echo   1. Unduh Python 3.10 / 3.11 / 3.12 dari https://www.python.org/downloads/
echo   2. Saat instalasi, WAJIB centang "Add python.exe to PATH" di bagian bawah.
echo   3. Setelah selesai instal Python, klik 2x lagi file setup.bat ini.
echo.
pause
exit /b 1

:ERR_VENV
echo.
echo [ERROR] Gagal membuat Virtual Environment .venv.
echo Pastikan instalasi Python Anda lengkap dan kapasitas penyimpanan mencukupi.
echo.
pause
exit /b 1

:ERR_PIP
echo.
echo [ERROR] Gagal mengunduh atau memasang paket dari requirements.txt.
echo Pastikan koneksi internet stabil, lalu jalankan ulang setup.bat.
echo.
pause
exit /b 1
