# SkinCek 💖 — Aplikasi Cek Kulit & Rekomendasi Skincare
Python + OOP + PySide6 • MySQL (atau SQLite otomatis) • Lottie • Pillow • gTTS/SpeechRecognition

## Menjalankan
```
pip install -r requirements.txt
python main.py
```
Akun demo: `admin / admin123` (Admin) dan `siti / siti123` (Pengguna).

## Memakai MySQL (XAMPP)
1. Start Apache + MySQL di XAMPP. (Opsional) impor `database/skincek_mysql.sql` lewat phpMyAdmin.
2. Salin `config.example.json` ke `C:\Users\<nama>\.skincek\config.json`, atur user/password.
3. Jalankan aplikasi; halaman login menampilkan "Database: MySQL ...". Bila MySQL mati → otomatis SQLite.

## Laporan web (PHP)
Salin folder `web/` ke `C:\xampp\htdocs\skincek\`, buka `http://localhost/skincek/laporan.php`.

## Membuat SkinCek.exe
* Windows: klik dua kali `build_exe.bat` → `dist\SkinCek.exe`
* GitHub: unggah folder ini → tab **Actions** → *Build SkinCek.exe* → unduh artifact `SkinCek-Windows`.

## Dokumen
`Laporan_SkinCek.docx / .pdf` (use case, DFD, flowchart, ERD, OOP, UI/UX 15 halaman) dan `docs/img/` (semua gambar).
Skrip pembuat aset: `tools/` (maskot/logo/ikon dengan Pillow, Lottie, mockup, diagram, screenshot).
