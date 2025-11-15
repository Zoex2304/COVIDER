# COVIDER — Panduan Setup & Instalasi

Panduan lengkap untuk cloning, konfigurasi, dan menjalankan proyek COVIDER dengan setup environment Python yang tepat.

---

## Prasyarat

- **Git** (untuk cloning repository)
- **Python 3.8+** (dengan pip)
- **Kredensial Kaggle API** (kaggle.json)
- **Terminal** (Git Bash, PowerShell, atau Command Prompt)



1. Clone Repository

Pilih salah satu dari dua branch yang tersedia:

### Branch: `main` (Versi Stabil)
Versi standar dengan fitur inti.

```bash
git clone https://github.com/Zoex2304/COVIDER.git
cd COVIDER
```

### Branch: `feature/advancemode` (Analitik Lanjutan)
Versi enhanced dengan analitik extended, preprocessing, dan visualisasi tambahan.

```bash
git clone https://github.com/Zoex2304/COVIDER.git
cd COVIDER
git checkout feature/advancemode
```

---

## 2. Verifikasi Struktur Proyek

Pastikan root proyek berisi file-file penting:

```
COVIDER/
├── run.py
├── requirements.txt
├── src/
├── data/
└── ...
```

Jika file berada di dalam subfolder (misalnya `wrapper/`), pindahkan ke root:

**PowerShell:**
```powershell
Copy-Item -Path .\wrapper\* -Destination . -Recurse -Force
Remove-Item -Path .\wrapper -Recurse -Force
```

**Git Bash / Linux / macOS:**
```bash
cp -r wrapper/* .
rm -rf wrapper
```

---

## 3. Konfigurasi Kaggle API

Proyek memerlukan autentikasi Kaggle API untuk akses dataset.

### Mendapatkan kaggle.json:
1. Login ke [Kaggle](https://www.kaggle.com)
2. Navigasi ke **Account → API → Create New API Token**
3. Download `kaggle.json`

### Penempatan:
Letakkan `kaggle.json` di direktori root proyek:

```
COVIDER/
├── run.py
├── requirements.txt
├── kaggle.json  ← Di sini
└── ...
```

### Keamanan:
Tambahkan ke `.gitignore` untuk mencegah credential terekspos:

```gitignore
kaggle.json
```

---

## 4. Setup Environment Python

### Verifikasi Instalasi Python

```bash
python --version
# atau
python3 --version
```

**Jika Python belum terinstal:**
- **Windows**: Download dari [python.org](https://www.python.org/downloads/windows/) (centang "Add Python to PATH")
- **macOS**: `brew install python` atau download dari python.org
- **Linux**: `sudo apt install python3 python3-venv -y`

### Membuat Virtual Environment

Di direktori root proyek (tempat `requirements.txt` berada):

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Git Bash / Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

Setelah virtual environment aktif:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 5. Menjalankan Server

Dengan virtual environment tetap aktif:

```bash
python run.py
```

Server akan berjalan dan menampilkan URL akses (biasanya `http://localhost:5000` atau port lain).

---

## 6. Menjalankan Skrip Test

Tersedia dua skrip PowerShell untuk testing. Jalankan dari PowerShell di root proyek:

### Test Advanced Analytics:
```powershell
.\test_advanced_analytics.ps1
```

### Test Endpoints:
```powershell
.\test_endpoints.ps1
```

Periksa output di terminal untuk memverifikasi bahwa endpoint dan analitik berfungsi dengan baik.

---

## 7. Lokasi Data & Hasil

### Visualisasi & Report:
```
D:\COVIDER\data\reports
```

### Data Processed (RAW):
```
D:\COVIDER\data\processed\covid_19_processed.csv
```

**Catatan:** Sesuaikan path dengan lokasi instalasi di mesin Anda.

---

## 8. Troubleshooting

### `ModuleNotFoundError`
- Pastikan virtual environment aktif
- Jalankan ulang `pip install -r requirements.txt`

### `python` command not found
- Verifikasi Python ditambahkan ke PATH saat instalasi
- Gunakan `python3` jika `python` tidak dikenali

### Permission denied saat menulis file
- **Windows**: Jalankan terminal sebagai Administrator
- **Linux/macOS**: Gunakan `sudo` jika diperlukan (tidak disarankan untuk venv)

### Git command not found
- Install Git dari [git-scm.com](https://git-scm.com)
- **Windows**: Pilih Git Bash saat instalasi
- **macOS**: `brew install git` atau install Xcode Command Line Tools
- **Linux**: `sudo apt install git -y`

### Virtual environment tidak aktif
Pastikan Anda melihat `(venv)` di awal prompt terminal. Jika tidak, aktifkan ulang:
```bash
# Windows
.\venv\Scripts\Activate.ps1

# Linux/macOS
source venv/bin/activate
```

---

## 9. Tips Keamanan

1. **Jangan commit credentials**: Tambahkan file sensitif ke `.gitignore`:
   ```gitignore
   kaggle.json
   .env
   *.key
   ```

2. **Gunakan environment variables**: Pertimbangkan menggunakan file `.env` untuk konfigurasi
3. **Update dependencies**: Jalankan `pip list --outdated` secara berkala
4. **Backup data**: Simpan backup dataset dan hasil analisis secara teratur

---

## 10. Workflow Development

### Aktivasi Environment:
Setiap kali membuka project baru:
```bash
cd COVIDER
# Aktifkan venv
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/macOS
```

### Update Dependencies:
Jika ada perubahan di `requirements.txt`:
```bash
pip install -r requirements.txt --upgrade
```

### Deaktivasi Environment:
Setelah selesai bekerja:
```bash
deactivate
```

---

## Support

Untuk pertanyaan atau masalah:
1. Periksa [Issues](https://github.com/Zoex2304/COVIDER/issues) di GitHub
2. Buat issue baru dengan detail lengkap
3. Sertakan log error dan environment info
