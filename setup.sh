#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "=========================================================="
echo "  Instalasi Otomatis - YOLO Object Detection Web Studio"
echo "=========================================================="
echo ""

if command -v python3 >/dev/null 2>&1; then
    PY_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PY_CMD="python"
else
    echo "[ERROR] Python 3 tidak ditemukan. Silakan instal Python 3.10 - 3.12 terlebih dahulu."
    exit 1
fi

echo "[1/3] Menggunakan interpreter: $($PY_CMD --version)"

if [ ! -f ".venv/bin/python" ]; then
    echo "[2/3] Membuat Virtual Environment (.venv)..."
    $PY_CMD -m venv .venv
else
    echo "[2/3] Virtual Environment (.venv) sudah tersedia."
fi

echo "[3/3] Menginstal pustaka dari requirements.txt..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

mkdir -p model

echo ""
echo "=========================================================="
echo "  INSTALASI BERHASIL!"
echo "  - Masukkan file model (.pt) Anda ke dalam folder: model/"
echo "  - Jalankan './run.sh' untuk memulai aplikasi."
echo "=========================================================="
