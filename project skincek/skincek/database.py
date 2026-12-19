"""Lapisan database (Singleton) — mendukung MySQL (XAMPP/phpMyAdmin) dan SQLite (otomatis jika MySQL tidak ada).

Atur lewat file  ~/.skincek/config.json  (lihat config.example.json) atau variabel lingkungan SKINCEK_ENGINE.
"""
import hashlib
import json
import os
import secrets
import sqlite3
from pathlib import Path

try:
    import pymysql
    from pymysql.err import IntegrityError as MyIntegrityError
except ImportError:  # pymysql opsional
    pymysql = None

    class MyIntegrityError(Exception):
        pass


def data_dir() -> Path:
    d = Path.home() / ".skincek"
    d.mkdir(exist_ok=True)
    return d


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


def load_config() -> dict:
    cfg = {"engine": "sqlite", "host": "127.0.0.1", "port": 3306, "user": "root", "password": "", "database": "skincek"}
    f = data_dir() / "config.json"
    if f.exists():
        try:
            cfg.update(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            pass
    if os.environ.get("SKINCEK_ENGINE"):
        cfg["engine"] = os.environ["SKINCEK_ENGINE"]
    for k in ("host", "user", "password", "database"):
        if os.environ.get("SKINCEK_DB_" + k.upper()):
            cfg[k] = os.environ["SKINCEK_DB_" + k.upper()]
    return cfg


class Database:
    """Singleton: seluruh aplikasi memakai satu koneksi yang sama."""
    _instance = None
    IntegrityErrors = (sqlite3.IntegrityError, MyIntegrityError)

    def __new__(cls, path=None):
        if cls._instance is None:
            inst = super().__new__(cls)
            inst._init(path)
            cls._instance = inst
        return cls._instance

    # ---- koneksi ----
    def _init(self, path):
        cfg = load_config()
        self.engine, self.info = "sqlite", ""
        if cfg["engine"] == "mysql":
            try:
                self._connect_mysql(cfg)
                self.engine = "mysql"
                self.info = f"MySQL {cfg['host']}:{cfg['port']}/{cfg['database']}"
            except Exception as e:  # MySQL mati -> pakai SQLite supaya aplikasi tetap jalan
                self.info = f"SQLite (MySQL gagal: {str(e)[:60]})"
        if self.engine == "sqlite":
            p = path or os.environ.get("SKINCEK_DB") or data_dir() / "skincek.db"
            self.conn = sqlite3.connect(str(p))
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys=ON")
            self.info = self.info or "SQLite lokal"
        self._create_tables()
        self._seed()

    def _connect_mysql(self, cfg):
        if pymysql is None:
            raise RuntimeError("library pymysql belum terpasang")
        base = dict(host=cfg["host"], port=int(cfg["port"]), user=cfg["user"], password=cfg["password"],
                    charset="utf8mb4", connect_timeout=3)
        tmp = pymysql.connect(**base)
        tmp.cursor().execute(f"CREATE DATABASE IF NOT EXISTS `{cfg['database']}` CHARACTER SET utf8mb4")
        tmp.close()
        self.conn = pymysql.connect(database=cfg["database"], cursorclass=pymysql.cursors.DictCursor, **base)

    def _sql(self, sql):
        return sql.replace("?", "%s") if self.engine == "mysql" else sql

    # ---- helper query ----
    def execute(self, sql, params=()):
        cur = self.conn.cursor()
        try:
            cur.execute(self._sql(sql), tuple(params))
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return cur

    def query(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), tuple(params))
        return [dict(r) for r in cur.fetchall()]

    def scalar(self, sql, params=()):
        rows = self.query(sql, params)
        return list(rows[0].values())[0] if rows else None

    # ---- skema: MASTER (master_*) dan TRANSAKSI (trx_*) ----
    def _create_tables(self):
        pk = "INT AUTO_INCREMENT PRIMARY KEY" if self.engine == "mysql" else "INTEGER PRIMARY KEY AUTOINCREMENT"
        tail = " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4" if self.engine == "mysql" else ""
        stmts = [
            f"CREATE TABLE IF NOT EXISTS master_user(id {pk}, username VARCHAR(50) NOT NULL UNIQUE, "
            "nama VARCHAR(100) NOT NULL, password_hash VARCHAR(128) NOT NULL, salt VARCHAR(32) NOT NULL, "
            f"role VARCHAR(10) NOT NULL DEFAULT 'user'){tail}",
            f"CREATE TABLE IF NOT EXISTS master_jenis_kulit(id {pk}, nama VARCHAR(50) NOT NULL UNIQUE, "
            f"deskripsi VARCHAR(255)){tail}",
            f"CREATE TABLE IF NOT EXISTS master_masalah(id {pk}, nama VARCHAR(50) NOT NULL UNIQUE, "
            f"bobot INT NOT NULL DEFAULT 10){tail}",
            f"CREATE TABLE IF NOT EXISTS master_produk(id {pk}, nama VARCHAR(100) NOT NULL, kategori VARCHAR(30) NOT NULL, "
            "jenis_kulit_id INT NULL, masalah_id INT NULL, harga INT NOT NULL DEFAULT 0, deskripsi VARCHAR(255), "
            "FOREIGN KEY (jenis_kulit_id) REFERENCES master_jenis_kulit(id) ON DELETE SET NULL, "
            f"FOREIGN KEY (masalah_id) REFERENCES master_masalah(id) ON DELETE SET NULL){tail}",
            f"CREATE TABLE IF NOT EXISTS master_rutinitas(id {pk}, nama VARCHAR(100) NOT NULL, "
            f"waktu VARCHAR(10) NOT NULL DEFAULT 'Pagi', urutan INT NOT NULL DEFAULT 1){tail}",
            f"CREATE TABLE IF NOT EXISTS trx_analisis(id {pk}, user_id INT NOT NULL, jenis_kulit_id INT NOT NULL, "
            "skor INT NOT NULL, catatan VARCHAR(255), tanggal VARCHAR(19) NOT NULL, "
            "FOREIGN KEY (user_id) REFERENCES master_user(id) ON DELETE CASCADE, "
            f"FOREIGN KEY (jenis_kulit_id) REFERENCES master_jenis_kulit(id)){tail}",
            f"CREATE TABLE IF NOT EXISTS trx_analisis_masalah(id {pk}, analisis_id INT NOT NULL, masalah_id INT NOT NULL, "
            "FOREIGN KEY (analisis_id) REFERENCES trx_analisis(id) ON DELETE CASCADE, "
            f"FOREIGN KEY (masalah_id) REFERENCES master_masalah(id)){tail}",
            f"CREATE TABLE IF NOT EXISTS trx_rekomendasi(id {pk}, analisis_id INT NOT NULL, produk_id INT NOT NULL, "
            "FOREIGN KEY (analisis_id) REFERENCES trx_analisis(id) ON DELETE CASCADE, "
            f"FOREIGN KEY (produk_id) REFERENCES master_produk(id) ON DELETE CASCADE){tail}",
            f"CREATE TABLE IF NOT EXISTS trx_checkin(id {pk}, user_id INT NOT NULL, rutinitas_id INT NOT NULL, "
            "tanggal VARCHAR(10) NOT NULL, UNIQUE(user_id, rutinitas_id, tanggal), "
            "FOREIGN KEY (user_id) REFERENCES master_user(id) ON DELETE CASCADE, "
            f"FOREIGN KEY (rutinitas_id) REFERENCES master_rutinitas(id) ON DELETE CASCADE){tail}",
        ]
        for s in stmts:
            self.execute(s)

    def _seed(self):
        if not self.scalar("SELECT COUNT(*) FROM master_rutinitas"):
            for n, w, u in [("Cuci muka dengan cleanser", "Pagi", 1), ("Pakai toner", "Pagi", 2),
                            ("Serum / essence", "Pagi", 3), ("Pelembap", "Pagi", 4), ("Sunscreen SPF 30+", "Pagi", 5),
                            ("Hapus makeup / cleansing", "Malam", 1), ("Cuci muka", "Malam", 2),
                            ("Serum treatment", "Malam", 3), ("Pelembap malam", "Malam", 4)]:
                self.execute("INSERT INTO master_rutinitas(nama,waktu,urutan) VALUES(?,?,?)", (n, w, u))
        if self.scalar("SELECT COUNT(*) FROM master_user"):
            return
        for u, n, p, r in [("admin", "Administrator", "admin123", "admin"),
                           ("siti", "Siti Aulia", "siti123", "user")]:
            salt = secrets.token_hex(8)
            self.execute("INSERT INTO master_user(username,nama,password_hash,salt,role) VALUES(?,?,?,?,?)",
                         (u, n, hash_password(p, salt), salt, r))
        for n, d in [("Normal", "Seimbang, tidak terlalu berminyak maupun kering."),
                     ("Kering", "Terasa ketarik, mudah bersisik dan kusam."),
                     ("Berminyak", "Produksi sebum tinggi, mengkilap di seluruh wajah."),
                     ("Kombinasi", "Berminyak di T-zone, normal/kering di pipi."),
                     ("Sensitif", "Mudah kemerahan, perih, dan iritasi.")]:
            self.execute("INSERT INTO master_jenis_kulit(nama,deskripsi) VALUES(?,?)", (n, d))
        for n, b in [("Jerawat", 18), ("Komedo", 10), ("Kulit kusam", 8),
                     ("Flek hitam", 12), ("Kemerahan", 10), ("Kulit mengelupas", 8)]:
            self.execute("INSERT INTO master_masalah(nama,bobot) VALUES(?,?)", (n, b))
        jk = {r["nama"]: r["id"] for r in self.query("SELECT * FROM master_jenis_kulit")}
        ms = {r["nama"]: r["id"] for r in self.query("SELECT * FROM master_masalah")}
        produk = [
            ("Gentle Gel Cleanser", "Cleanser", None, None, 55000, "Pembersih lembut untuk semua kulit."),
            ("Daily Sunscreen SPF 50", "Sunscreen", None, None, 85000, "Wajib dipakai setiap pagi."),
            ("Oil Control Toner", "Toner", jk["Berminyak"], None, 70000, "Mengontrol minyak berlebih."),
            ("Salicylic Acid Serum 2%", "Serum", jk["Berminyak"], ms["Jerawat"], 95000, "Membantu mengurai jerawat."),
            ("BHA Pore Cleanser", "Cleanser", jk["Kombinasi"], ms["Komedo"], 75000, "Mengangkat komedo di T-zone."),
            ("Hydrating Cream", "Moisturizer", jk["Kering"], ms["Kulit mengelupas"], 90000, "Melembapkan intens."),
            ("Hyaluronic Essence", "Serum", jk["Kering"], None, 120000, "Menjaga kelembapan kulit."),
            ("Vitamin C Brightening Serum", "Serum", jk["Normal"], ms["Kulit kusam"], 130000, "Mencerahkan kulit kusam."),
            ("Niacinamide 10% Serum", "Serum", None, ms["Flek hitam"], 110000, "Memudarkan flek hitam."),
            ("Centella Soothing Cream", "Moisturizer", jk["Sensitif"], ms["Kemerahan"], 105000, "Menenangkan kemerahan."),
            ("Fragrance-Free Toner", "Toner", jk["Sensitif"], None, 65000, "Toner bebas pewangi."),
            ("Clay Mask Purifying", "Masker", jk["Kombinasi"], ms["Jerawat"], 80000, "Masker tanah liat mingguan."),
        ]
        for p in produk:
            self.execute("INSERT INTO master_produk(nama,kategori,jenis_kulit_id,masalah_id,harga,deskripsi) "
                         "VALUES(?,?,?,?,?,?)", p)
