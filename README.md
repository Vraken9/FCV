# YOLO Vision — Plug-and-Play Object Detection Web Studio

Aplikasi web modern dan minimalis berbasis **Flask + Ultralytics YOLO + OpenCV** untuk pengujian model deteksi objek baik melalui **Unggahan Gambar** maupun **Kamera Real-Time HD (termasuk kamera HP via Camo Studio)**.

Dirancang secara **Plug-and-Play**: Anda cukup memasukkan file model `.pt` hasil pelatihan Anda sendiri ke dalam folder `model/`, dan seluruh tampilan antarmuka (daftar kelas objek, kartu ringkasan jumlah objek, hingga warna *bounding box*) akan **menyesuaikan secara otomatis tanpa perlu mengubah kode HTML atau Python**.

---

## Fitur Utama

- **Plug-and-Play Custom Model (`.pt`)**: Mendukung model YOLOv8 / YOLOv9 / YOLOv10 / YOLO11 custom apa pun. Bisa menaruh banyak file `.pt` di folder `model/` atau mengunggah langsung lewat tombol **`+ Unggah .pt`** di browser.
- **2 Mode Deteksi Terintegrasi**:
  1. **Mode Gambar (`/upload`)**: Mendukung klik pilih file, *Drag & Drop*, tempel langsung dari clipboard (`Ctrl + V`), pembanding gambar *Deteksi vs Asli*, serta jepretan tunggal langsung dari kamera.
  2. **Mode Kamera Live HD (`/realtime`)**: Streaming MJPEG latensi rendah dengan dukungan resolusi `480p`, `720p HD`, dan `1080p Full HD`, fitur *Mirror*, *Snapshot*, layar penuh, dan indikator FPS *real-time*.
- **Dukungan Kamera Eksternal (Camo Studio)**: Otomatis memindai nama perangkat kamera asli di sistem operasi dan memprioritaskan virtual camera **Camo** agar kamera HP tampil tajam.
- **Lintas Sistem Operasi & Anti-Bentrok Port**: Berjalan di **Windows 10/11**, **macOS (Intel & Apple Silicon M1/M2/M3)**, dan **Linux**, serta otomatis mencari port alternatif (`5050`, `5001`, dst.) apabila port `5000` sedang dipakai aplikasi lain.
- **UI Minimalis (Dark & Light Mode)**: Tampilan bersih bergaya *workbench* monokrom yang fokus pada kejelasan visual.

---

## Struktur Folder

```text
FCV/
├── model/
│   ├── README.md          # Petunjuk folder model
│   └── best.pt            # Model contoh bawaan (deteksi gunting, penggaris, pulpen)
├── realtime/
│   ├── app.py             # Entry-point alternatif khusus halaman kamera live
│   └── index.html         # Antarmuka web Mode Kamera Live
├── app.py                 # Server utama Flask (melayani Mode Gambar & Kamera Live)
├── camera_manager.py      # Core Engine lintas-OS & Dynamic Model Loader
├── index.html             # Antarmuka web Mode Deteksi Gambar
├── requirements.txt       # Daftar dependensi Python lintas platform
├── setup.bat              # Skrip instalasi otomatis 1-klik (Windows)
├── run.bat                # Skrip menjalankan aplikasi 1-klik (Windows)
├── setup.sh               # Skrip instalasi otomatis (macOS / Linux)
└── run.sh                 # Skrip menjalankan aplikasi (macOS / Linux)
```

---

## Prasyarat Sistem

1. **Python versi `3.9`, `3.10`, `3.11`, atau `3.12`** (direkomendasikan Python `3.10` – `3.12`).
   - Unduh dari [python.org/downloads](https://www.python.org/downloads/).
   - **Khusus Windows**: Wajib mencentang kotak **`Add python.exe to PATH`** di bagian bawah jendela instalasi Python.
2. **Git** (opsional, Anda juga bisa mengunduh lewat tombol **Code -> Download ZIP** di GitHub).
3. **Camo Studio** (opsional, jika ingin memakai kamera HP yang jernih sebagai kamera eksternal):
   - Instal aplikasi **Camo Studio** di laptop ([reincubate.com/camo](https://reincubate.com/camo/)) dan aplikasi **Camo** di Android / iPhone.

---

## Panduan Pemasangan (Pilih Sesuai Environment Laptop Anda)

Pertama, unduh atau *clone* repository ini:

```bash
git clone https://github.com/Vraken9/FCV.git
cd FCV
```

*(Jika mengunduh file ZIP dari GitHub, ekstrak terlebih dahulu lalu buka folder hasil ekstraknya).*

---

### Cara 1: Windows — Otomatis 1-Klik (Paling Mudah & Direkomendasikan)

Cara ini membuat *virtual environment* `.venv` secara otomatis tanpa perlu mengetik perintah terminal dan bebas dari masalah pemblokiran *ExecutionPolicy* PowerShell:

1. Buka folder proyek di **File Explorer**.
2. Klik 2 kali file **`setup.bat`** dan tunggu hingga proses pengunduhan paket selesai (`INSTALASI BERHASIL!`).
3. Klik 2 kali file **`run.bat`** setiap kali ingin menjalankan aplikasi — browser akan terbuka otomatis ke `http://localhost:5000`.

---

### Cara 2: Windows — Manual lewat Terminal (CMD / PowerShell / VS Code)

#### Jika menggunakan Command Prompt (CMD):
```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

#### Jika menggunakan Windows PowerShell:
> **Catatan:** Jika muncul pesan merah *`Activate.ps1 cannot be loaded because running scripts is disabled`*, jalankan perintah izin sementara ini terlebih dahulu:
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> ```

Lalu jalankan:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

*(Atau Anda dapat langsung memanggil `.\.venv\Scripts\python.exe app.py` tanpa perlu mengaktifkan `Activate.ps1`).*

---

### Cara 3: Pengguna Anaconda / Miniconda (`conda`) — Semua OS

Jika laptop Anda menggunakan **Anaconda** atau **Miniconda**:

```bash
conda create -n yolo_web python=3.11 -y
conda activate yolo_web
pip install -r requirements.txt
python app.py
```

---

### Cara 4: Pengguna macOS (Intel / Apple Silicon M1–M3) & Linux

Menggunakan skrip otomatis:
```bash
chmod +x setup.sh run.sh
./setup.sh
./run.sh
```

Atau secara manual:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

> **Catatan Pengguna MacBook:** Di macOS Monterey ke atas, port `5000` sering dipakai oleh sistem *AirPlay Receiver*. Aplikasi ini **otomatis mendeteksi** hal tersebut dan berpindah ke `http://localhost:5050` — perhatikan alamat URL yang tercetak di terminal.

---

### Opsional: Akselerasi GPU NVIDIA (CUDA)

Secara bawaan aplikasi sudah berjalan lancar menggunakan **CPU** (menggunakan resolusi inferensi internal `640px` di atas frame kamera HD). Namun jika laptop Anda memiliki kartu grafis **NVIDIA GeForce GTX / RTX** dan ingin memakai CUDA, jalankan perintah ini di dalam environment aktif Anda:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

---

## Cara Memakai File Model `.pt` Anda Sendiri

Anda **tidak perlu mengubah kode apa pun** untuk memakai model deteksi objek milik Anda sendiri:

### Metode A — Lewat Folder `model/`
1. Ambil file `.pt` hasil training YOLO Anda (misalnya dari Google Colab `runs/detect/train/weights/best.pt`).
2. Anda boleh menamainya bebas (contoh: `model_buah.pt`, `apd_yolo.pt`, atau menimpa `best.pt`).
3. Masukkan file tersebut ke dalam folder **`model/`**.
4. Jika aplikasi sedang menyala, klik tombol **`Muat Ulang`** pada panel **Model YOLO (.pt)** di sisi kanan web, lalu pilih model Anda di dropdown.

### Metode B — Unggah Langsung dari Browser
1. Jalankan aplikasi dan buka halaman web di browser.
2. Pada kartu **Model YOLO (.pt)** di sebelah kanan, klik tombol **`+ Unggah .pt`**.
3. Pilih file `.pt` dari laptop Anda — file akan otomatis tersimpan ke folder `model/` dan langsung diaktifkan beserta seluruh kelas objeknya!

---

## Cara Menghubungkan Kamera HP Jernih (Camo Studio)

1. Instal dan buka **Camo Studio** di laptop serta aplikasi **Camo** di ponsel Anda.
2. Hubungkan ponsel ke laptop menggunakan **kabel USB** (disarankan agar bebas *delay*) atau Wi-Fi, dan atur resolusi di Camo Studio ke **720p** atau **1080p**.
3. Buka tab **Kamera Live** (`http://localhost:5000/realtime`) di aplikasi web ini.
4. Klik tombol *Refresh* kamera di sebelah dropdown kamera, lalu pilih **`Camo (Kamera Eksternal)`** dan resolusi **`720p`** atau **`1080p`**.

---

## Troubleshooting (Solusi Kendala Umum)

| Kendala / Pesan Error | Penyebab | Solusi |
| :--- | :--- | :--- |
| `'python' is not recognized as an internal or external command` | Python belum ditambahkan ke `PATH` Windows. | Gunakan `setup.bat` (otomatis mencari launcher `py -3`), atau instal ulang Python dari python.org dengan mencentang **Add python.exe to PATH**. |
| `OSError: [WinError 126] Error loading "fbgemm.dll" or "c10.dll"` pada Windows | Laptop Windows belum memiliki komponen C++ runtime yang dibutuhkan PyTorch. | Unduh & instal [Microsoft Visual C++ Redistributable x64 terbaru](https://aka.ms/vs/17/release/vc_redist.x64.exe), lalu *restart* laptop. |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Kebijakan keamanan default Windows PowerShell. | Gunakan **`run.bat`** (klik 2x), atau jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` di PowerShell. |
| Kamera tidak terbuka / layar gelap di tab **Kamera Live** | Kamera sedang dipakai aplikasi lain (Zoom, Google Meet, OBS, tab lain) atau Camo belum tersambung ke HP. | Tutup aplikasi video lain yang memakai kamera, pastikan video HP sudah tampil di jendela aplikasi **Camo Studio**, lalu klik tombol *Refresh* kamera di web. |
| Di Linux muncul `ImportError: libGL.so.1: cannot open shared object file` | Paket pustaka grafis sistem Linux belum terpasang. | Jalankan `sudo apt update && sudo apt install -y libgl1 libglib2.0-0` (Ubuntu/Debian). |
| Port `5000` bentrok dengan aplikasi lain | Ada server lain atau *AirPlay Receiver* (macOS) di port `5000`. | Aplikasi otomatis memilih port kosong (`5050` / `5001`). Lihat URL lengkap `http://localhost:XXXX` yang muncul di layar terminal. |
