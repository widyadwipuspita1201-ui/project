# SkinCek — Dokumentasi Proyek

## 1. Tema
**Kesehatan & perawatan kulit (skincare)** — aplikasi desktop edukatif untuk mengenali jenis kulit, menghitung skor kesehatan kulit, dan mendapat rekomendasi produk.

## 2. Produksi
| Tahap | Kegiatan | Tools |
|---|---|---|
| Analisis | Kebutuhan, aktor, use case | Draw.io / Mermaid |
| Desain | UI/UX, maskot, DFD, flowchart, ERD | Figma, Pillow |
| Implementasi | Python + PySide6 + OOP + SQLite/MySQL | VS Code |
| Pengujian | Uji login, CRUD, analisis, validasi | Manual + offscreen Qt |
| Packaging | Jadi `SkinCek.exe` | PyInstaller (`build_exe.bat`) |

## 3. Rancangan Sistem
Arsitektur berlapis (layered):
`View (ui.py, widgets.py, main.py)` → `Model & Service (models.py)` → `Database (database.py)`.

## 4. Use Case & Aktor
Aktor: **Admin** dan **Pengguna**.
```mermaid
flowchart LR
  P((Pengguna)) --> L[Registrasi / Login]
  P --> C[Cek Kulit]
  P --> R[Lihat / Ubah catatan / Hapus Riwayat]
  P --> K[Lihat Katalog Produk]
  A((Admin)) --> L
  A --> M1[CRUD Produk]
  A --> M2[CRUD Jenis Kulit]
  A --> M3[CRUD Masalah Kulit]
  A --> M4[CRUD Pengguna]
  A --> R
  C -.include.-> H[Hitung Skor & Rekomendasi]
```

## 5. DFD (Data Flow Diagram)
**Level 0**
```mermaid
flowchart LR
  P[Pengguna] -- data login, jawaban kulit --> S((SkinCek))
  S -- hasil analisis, rekomendasi --> P
  A[Admin] -- data master --> S
  S -- laporan riwayat --> A
  S <--> D[(Database)]
```
**Level 1**
```mermaid
flowchart LR
  P[Pengguna] --> P1((1.0 Autentikasi)) --> D1[(master_user)]
  P --> P2((2.0 Analisis Kulit))
  D2[(master_jenis_kulit)] --> P2
  D3[(master_masalah)] --> P2
  D4[(master_produk)] --> P2
  P2 --> D5[(trx_analisis)]
  P2 --> D6[(trx_analisis_masalah)]
  P2 --> D7[(trx_rekomendasi)]
  D5 --> P3((3.0 Kelola Riwayat)) --> P
  A[Admin] --> P4((4.0 Kelola Master)) --> D1 & D2 & D3 & D4
```

## 6. Flowchart Alur Aplikasi
```mermaid
flowchart TD
  S([Mulai]) --> L[Halaman Login]
  L -->|Daftar| RG[Registrasi] --> L
  L --> V{Login valid?}
  V -- Tidak --> L
  V -- Ya --> D[Dashboard]
  D --> M{Pilih menu}
  M --> C[Cek Kulit: jawab 4 pertanyaan + pilih masalah]
  C --> Z{Lengkap?}
  Z -- Tidak --> C
  Z -- Ya --> X[Tentukan jenis kulit, hitung skor, buat rekomendasi]
  X --> Y[Simpan transaksi] --> H[Tampilkan hasil + animasi skor]
  M --> RW[Riwayat: detail / ubah / hapus]
  M --> PR[Katalog Produk]
  M -->|Admin| MS[CRUD Master]
  M --> LO[Logout] --> E([Selesai])
```

## 7. Penerapan OOP di Aplikasi
| Konsep | Penerapan |
|---|---|
| **Abstraksi** | `BaseModel(ABC)` memiliki method abstrak `validate()` dan CRUD `save/delete/find/rows`. |
| **Pewarisan** | `User, JenisKulit, Masalah, Produk, Analisis` mewarisi `BaseModel`; `CrudPage, DashboardPage, CekKulitPage, RiwayatPage` mewarisi `BasePage`. |
| **Polimorfisme** | `validate()` & `apply_form()` berbeda di tiap model (mis. `User.apply_form` meng-hash password); `refresh()` berbeda di tiap halaman. |
| **Enkapsulasi** | Data model disimpan di `_data`, password hanya disimpan sebagai hash PBKDF2 + salt lewat `User.set_password()`. |
| **Singleton** | `Database` hanya satu instance/koneksi. |
| **Service class** | `AnalisisService` memisahkan logika bisnis dari UI. |
| **Komposisi** | `MainWindow` tersusun dari banyak `Page`; `ResultDialog` memakai `Mascot` & `ScoreRing`. |
| **Reusability** | `CrudPage` generik: 1 kelas dipakai untuk 4 tabel master. |

## 8. Database: Tabel Master vs Transaksi
**Tabel Master** (data referensi, jarang berubah): `master_user`, `master_jenis_kulit`, `master_masalah`, `master_produk`, `master_rutinitas`.
**Tabel Transaksi** (tercatat tiap pemeriksaan): `trx_analisis`, `trx_analisis_masalah`, `trx_rekomendasi`, `trx_checkin`.
```mermaid
erDiagram
  master_user ||--o{ trx_checkin : centang
  master_rutinitas ||--o{ trx_checkin : langkah
  master_user ||--o{ trx_analisis : melakukan
  master_jenis_kulit ||--o{ trx_analisis : hasil
  master_jenis_kulit ||--o{ master_produk : cocok_untuk
  master_masalah ||--o{ master_produk : mengatasi
  trx_analisis ||--o{ trx_analisis_masalah : memiliki
  master_masalah ||--o{ trx_analisis_masalah : dipilih
  trx_analisis ||--o{ trx_rekomendasi : menghasilkan
  master_produk ||--o{ trx_rekomendasi : direkomendasikan
```
**CRUD**: Create/Read/Update/Delete tersedia di semua master (Admin) dan transaksi (Riwayat: tambah lewat Cek Kulit, lihat detail, ubah catatan, hapus).

## 9. Library & Animasi
PySide6 (GUI), `QPropertyAnimation` (fade antar halaman), `QVariantAnimation` (maskot memantul, cincin skor, count-up angka), `QPainter` + gradien radial (maskot 3D), SQLite (bawaan Python), PyInstaller (packaging). Opsional pengembangan: Lottie, gTTS/SpeechRecognition (asisten suara), MySQL.

## 10. Identitas Visual
**Maskot "Tetes"**: tetesan 3D berwarna **pink permen**, berpita **lavender** di kepala, pipi merona, mata bulat besar berkilau, senyum kecil. Pose: memantul ceria (login/dashboard), pose kecil di dialog hasil.
**Logo**: tulisan **"SkinCek"** tipografi tebal (Poppins/Nunito ExtraBold) berwarna **putih** di atas gradien **pink**, dengan hati-hati kecil melayang.
**Palet (tema Pinky Cute)**: Pink `#FF7EB6`, Hot pink `#E8559A`, Pink pastel `#FFE3EF`, Krem pink `#FFF0F6`, Lavender `#A66CFF`, Teks `#4A2040`. Gaya: modern, playful, rounded, edukatif.

**Prompt jika ingin versi ilustrasi 3D render (Midjourney/dll):**
> 3D rendered cute mascot, a candy-pink water droplet character with a lavender ribbon bow, big glossy black eyes, pink blush cheeks, soft smile, Pixar style, soft studio lighting, pastel background, bold rounded logo text "SkinCek" in pink, high detail.

## 11. Rancangan UI/UX (urut dari buka sampai logout)
| No | Halaman | Gambar | Komponen utama |
|---|---|---|---|
| 1 | Login | img/01_login.png | Maskot, logo, input username/password, tombol Masuk/Daftar |
| 2 | Registrasi | img/02_register.png | Input username, nama, password |
| 3 | Dashboard | img/03_dashboard.png | Sidebar, 4 kartu statistik animasi, tips, tombol Mulai Cek |
| 4 | Cek Kulit | img/04_cek_kulit.png | 4 kartu pertanyaan radio, checkbox masalah, tombol Analisis |
| 5 | Hasil Analisis | img/10_hasil.png | Cincin skor animasi, jenis kulit, rekomendasi produk |
| 5b | Rutinitas Harian | img/11_rutinitas.png | Checklist pagi/malam, progress bar, streak 🔥 |
| 6 | Riwayat | img/05_riwayat.png | Tabel transaksi, Detail / Ubah / Hapus |
| 7 | Katalog Produk | img/06_produk.png | Tabel + CRUD (admin) |
| 8 | Jenis Kulit | img/07_jenis_kulit.png | CRUD master |
| 9 | Masalah Kulit | img/08_masalah.png | CRUD master |
| 9b | Langkah Rutinitas | img/12_langkah_rutinitas.png | CRUD master langkah rutinitas |
| 10 | Pengguna | img/09_pengguna.png | CRUD master |
| 11 | Logout | tombol di sidebar | Konfirmasi lalu kembali ke Login |

Navigasi: sidebar kiri tetap (aktif = kartu putih), transisi fade 380 ms, konsisten rounded 14–22 px.

## 12. Fitur Unggulan (baru)
| Fitur | Penjelasan | Kelas |
|---|---|---|
| 🌸 Rutinitas harian + streak | Centang langkah skincare pagi/malam (transaksi `trx_checkin`), progress bar & streak hari beruntun | `RutinitasPage`, `Checkin`, `Rutinitas` |
| 📈 Grafik tren skor | Garis skor 7 pemeriksaan terakhir, animasi menggambar | `SkorChart` |
| 📄 Ekspor PDF | Simpan hasil analisis jadi PDF | `export_pdf` |
| 🔊 Bacakan hasil | Suara bahasa Indonesia (gTTS, butuh internet) via Qt Multimedia | `Speaker` |
| 💖 Hati melayang | Animasi hati di login & dashboard | `HeartsFrame` |

## 13. Cara Menjalankan & Download (.exe)
```
pip install -r requirements.txt
python main.py                 # jalankan
```
Buat file **SkinCek.exe** (di Windows): klik dua kali `build_exe.bat` → hasil di `dist\SkinCek.exe` (bisa dibagikan/download).
Akun demo: `admin / admin123`, `siti / siti123`. Database otomatis dibuat di `~/.skincek/skincek.db`.
