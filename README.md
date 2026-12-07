# SkinCek 🌸
1. Nyalakan Apache + MySQL di XAMPP, buka phpMyAdmin -> Import `schema.sql`
2. `pip install -r requirements.txt`
3. `python main.py`
4. (Opsional) taruh gambar maskot di `assets/mascot.png` (PNG transparan).

## Jadikan .exe
pyinstaller --noconsole --onefile --name SkinCek --add-data "assets;assets" main.py

## Catatan
- Atur user/password MySQL di `db.py` (variabel CFG).
- Hasil analisis = estimasi kasar, bukan diagnosis medis.
