SkinCek
Aplikasi desktop untuk mengecek jenis kulit dan mendapatkan rekomendasi skincare.
Dibuat menggunakan Python, konsep Object-Oriented Programming (OOP), dan database MySQL.
Tentang Aplikasi
SkinCek membantu pengguna mengenali jenis kulit, menghitung skor kesehatan kulit dari 0 sampai 100, serta mendapatkan rekomendasi skincare yang sesuai.

Aplikasi ini menyediakan fitur pemeriksaan kulit, rutinitas harian, riwayat pemeriksaan, katalog produk, grafik perkembangan skor, dan ekspor hasil ke PDF.
Fitur Utama
1. Cek Kulit
   Pengguna menjawab empat pertanyaan dan memilih masalah kulit untuk mendapatkan hasil analisis.
2. Input Suara
   Pengguna dapat menyampaikan keluhan melalui suara.
3. Unggah Foto
   Pengguna dapat menambahkan foto saat melakukan pemeriksaan.
4. Rutinitas Harian
   Checklist perawatan skincare pagi dan malam, kalender, pengingat, dan streak rutinitas.
5. Riwayat Pemeriksaan
   Menampilkan hasil pemeriksaan sebelumnya, pencarian, filter, detail hasil, dan rekomendasi produk.
6. Katalog Produk
   Menampilkan produk skincare berdasarkan kategori, jenis kulit, dan masalah kulit. Pengguna juga dapat menambahkan produk ke favorit.
7. Grafik Tren Skor
   Menampilkan perkembangan skor kesehatan kulit.
8. Unduh PDF
   Hasil pemeriksaan dapat disimpan dalam bentuk PDF.
9. CRUD
   Pengelolaan data pengguna, produk, jenis kulit, masalah kulit, rutinitas, dan riwayat pemeriksaan.
10. Hak Akses
    Terdapat dua peran, yaitu Admin dan Pengguna.
Penerapan OOP
1. Abstraksi
   Menggunakan BaseModel sebagai kelas dasar dengan method validate().
2. Pewarisan
   Kelas User, Produk, dan Analisis mewarisi BaseModel. Halaman aplikasi mewarisi BasePage.
3. Polimorfisme
   Method seperti validate(), apply_form(), dan refresh() dapat memiliki perilaku berbeda pada setiap kelas.
4. Enkapsulasi
   Data dikelola melalui atribut internal. Password disimpan dalam bentuk hash menggunakan PBKDF2 dan salt.
5. Singleton
   Kelas Database digunakan untuk mengelola satu koneksi database aplikasi.
6. Service Class
   AnalisisService digunakan untuk memisahkan proses analisis dari tampilan aplikasi.
Database
SkinCek menggunakan MySQL melalui XAMPP dan phpMyAdmin. SQLite tersedia sebagai database cadangan apabila MySQL tidak aktif.

Tabel master:
- master_user
- master_jenis_kulit
- master_masalah
- master_produk
- master_rutinitas
Tabel transaksi:
- trx_analisis
- trx_analisis_masalah
- trx_rekomendasi
- trx_checkin
Cara Menjalankan
1. Ekstrak file proyek terlebih dahulu.
2. Buka terminal pada folder proyek.
3. Instal kebutuhan aplikasi dengan perintah:
   pip install -r requirements.txt
4. Jalankan aplikasi dengan perintah:
   python main.py
Akun Demo
Admin:
- Username: admin
- Password: admin123
Pengguna:
- Username: siti
- Password: siti123
Menggunakan MySQL
1. Buka XAMPP Control Panel.
2. Jalankan MySQL dan Apache.
3. Buka http://localhost/phpmyadmin.
4. Pilih menu Import.
5. Pilih file database/skincek_mysql.sql.
6. Jalankan proses import.
7. Salin config.example.json ke lokasi berikut:
   C:\Users<nama>.skincek\config.json
8. Jalankan aplikasi dan periksa informasi database pada halaman login.
Jika MySQL tidak aktif, aplikasi akan menggunakan SQLite secara otomatis.
Membuat File EXE
Pada Windows, jalankan file build_exe.bat.
Hasil aplikasi dapat ditemukan di folder dist dengan nama SkinCek.exe.

Untuk proses build melalui GitHub, unggah proyek ke repository, buka tab Actions, pilih Build SkinCek.exe, lalu unduh artifact SkinCek-Windows.
Struktur Proyek
skincek/
- main.py: bagian utama untuk menjalankan aplikasi.
- models.py: kelas OOP dan AnalisisService.
- database.py: pengelolaan koneksi MySQL dan SQLite.
- ui.py: tampilan halaman aplikasi.
- widgets.py: komponen tampilan, grafik, suara, dan PDF.
- assets/: logo, ikon, maskot, dan animasi.
- database/: file database MySQL.
- web/: file laporan web dan pendukungnya.
- tools/: alat bantu aset dan diagram.
- docs/: dokumentasi, screenshot, dan laporan.
Teknologi
- Python
- PySide6
- MySQL dan SQLite
- Pillow
- Lottie
- gTTS
- SpeechRecognition
- PyAudio
- HTML, CSS, JavaScript, dan PHP
- XAMPP dan phpMyAdmin
- PyInstaller
Dokumentasi
Laporan lengkap:
- Laporan_SkinCek.pdf
- Laporan_SkinCek.docx
Pembuat
Nama: Isi nama kamu

NIM: Isi NIM kamu

Kelas: Isi kelas atau mata kuliah

Dibuat menggunakan Python dan konsep OOP.
