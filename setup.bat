@echo off
setlocal
cd /d "%~dp0"

echo ==========================================================
echo   Instalasi Otomatis - YOLO Object Detection Web Studio
echo ==========================================================
echo.

set "PY_CMD="

:: Cek Python standar terlebih dahulu
python --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "PY_CMD=python"
    goto :FOUND_PYTHON
)

:: Fallback ke Python Launcher Windows (py -3)
py -3 --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "PY_CMD=py -3"
    goto :FOUND_PYTHON
)

echo [ERROR] Python tidak ditemukan di laptop ini!
echo Silakan instal Python 3.10 - 3.12 dari https://www.python.org/downloads/
echo PENTING: Centang pilihan "Add python.exe to PATH" saat instalasi.
echo.
pause
exit /b 1

:FOUND_PYTHON
echo [1/3] Menggunakan interpreter: %PY_CMD%
%PY_CMD% --version
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [2/3] Membuat Virtual Environment (.venv)...
    %PY_CMD% -m venv ".venv"
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Gagal membuat virtual environment .venv.
        pause
        exit /b 1
    )
) else (
    echo [2/3] Virtual Environment (.venv) sudah tersedia.
)
echo.

echo [3/3] Menginstal pustaka yang dibutuhkan (Flask, Ultralytics YOLO, OpenCV)...
echo       Proses ini memerlukan koneksi internet dan mungkin memakan waktu beberapa menit.
echo.
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Terjadi kendala saat menginstal paket dari requirements.txt.
    echo Pastikan koneksi internet stabil lalu jalankan ulang setup.bat.
    pause
    exit /b 1
)

if not exist "model" mkdir "model"

echo.
echo ==========================================================
echo   INSTALASI BERHASIL!
echo   - Masukkan file model (.pt) Anda ke dalam folder: model\
echo   - Klik 2x file "run.bat" untuk menjalankan aplikasi.
echo ==========================================================
echo.
pause
