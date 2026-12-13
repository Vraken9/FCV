# Folder Model YOLO (`model/`)

Letakkan file model Ultralytics YOLO (`.pt`) hasil pelatihan Anda di dalam folder ini.

### Ketentuan
1. **Bebas Nama File**: File tidak harus bernama `best.pt` (contoh: `kelompok1.pt`, `deteksi_buah.pt`, `yolo11n_custom.pt`).
2. **Otomatis Terbaca (*Plug-and-Play*)**: Aplikasi akan otomatis membaca seluruh daftar kelas objek (`model.names`) dari file `.pt` Anda dan memperbarui tampilan antarmuka web tanpa perlu mengubah kode HTML atau Python.
3. **Mendukung Banyak Model Sekaligus**: Jika Anda menaruh lebih dari satu file `.pt` di folder ini, Anda dapat mengganti model yang aktif langsung melalui dropdown **Model YOLO (.pt)** di halaman web.
