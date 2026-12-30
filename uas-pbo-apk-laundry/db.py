import hashlib, os, sqlite3, sys

class Database:
    """Enkapsulasi koneksi: halaman tidak menyentuh koneksi langsung."""
    def __init__(self):
        if getattr(sys, "frozen", False):
            folder = os.path.dirname(sys.executable)
        else:
            folder = os.path.dirname(os.path.abspath(__file__))
        self.__conn = sqlite3.connect(os.path.join(folder, "laundry.db"))
        self.__conn.executescript("""
            CREATE TABLE IF NOT EXISTS pengguna(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE, salt TEXT NOT NULL, sandi TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS pelanggan(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL, telepon TEXT NOT NULL, alamat TEXT);
            CREATE TABLE IF NOT EXISTS layanan(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL, harga INTEGER NOT NULL,
                satuan TEXT NOT NULL DEFAULT 'kg');
            CREATE TABLE IF NOT EXISTS transaksi(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pelanggan_id INTEGER NOT NULL,
                tanggal TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                total INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Menunggu'
                    CHECK(status IN ('Menunggu','Diproses','Selesai','Sudah Diambil')),
                FOREIGN KEY (pelanggan_id) REFERENCES pelanggan(id));
            CREATE TABLE IF NOT EXISTS detail_transaksi(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaksi_id INTEGER NOT NULL, layanan_id INTEGER NOT NULL,
                jumlah REAL NOT NULL, harga INTEGER NOT NULL, subtotal INTEGER NOT NULL,
                FOREIGN KEY (transaksi_id) REFERENCES transaksi(id),
                FOREIGN KEY (layanan_id) REFERENCES layanan(id));
            CREATE TABLE IF NOT EXISTS pembayaran(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaksi_id INTEGER NOT NULL, jumlah INTEGER NOT NULL,
                metode TEXT NOT NULL,
                tanggal TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (transaksi_id) REFERENCES transaksi(id));
            CREATE TABLE IF NOT EXISTS pengaturan(
                id INTEGER PRIMARY KEY, nama_usaha TEXT, alamat TEXT, telepon TEXT);
            INSERT OR IGNORE INTO pengaturan VALUES (1,'Rezky Laundry','','');
                       INSERT INTO layanan (nama,harga,satuan)
            SELECT * FROM (
                SELECT 'Cuci Kering',6000,'kg'
                UNION ALL SELECT 'Cuci Setrika',7000,'kg'
                UNION ALL SELECT 'Cuci Setrika Kilat',10000,'kg'
                UNION ALL SELECT 'Bed Cover',25000,'pcs'
                UNION ALL SELECT 'Selimut',15000,'pcs'
                UNION ALL SELECT 'Sprei',10000,'pcs'
                UNION ALL SELECT 'Bantal',10000,'pcs'
                UNION ALL SELECT 'Boneka',15000,'pcs'
                UNION ALL SELECT 'Karpet',15000,'m2'
                UNION ALL SELECT 'Gorden',10000,'kg'
                UNION ALL SELECT 'Sajadah',10000,'pcs'
                UNION ALL SELECT 'Jaket',15000,'pcs'
                UNION ALL SELECT 'Jas',25000,'pcs'
                UNION ALL SELECT 'Gaun',30000,'pcs'
                UNION ALL SELECT 'Kebaya',25000,'pcs'
                UNION ALL SELECT 'Sepatu',20000,'pasang'
                UNION ALL SELECT 'Tas',20000,'pcs'
                UNION ALL SELECT 'Helm',15000,'pcs'
            ) WHERE NOT EXISTS (SELECT 1 FROM layanan);
        """)
        self.__conn.commit()

    def query(self, sql, args=()):
        cur = self.__conn.cursor()
        cur.execute(sql, args)
        rows = cur.fetchall()
        self.__conn.commit()
        return rows

    def execute(self, sql, args=()):
        return self.transaction(lambda cur: (cur.execute(sql, args), cur.lastrowid)[1])

    def transaction(self, work):
        cur = self.__conn.cursor()
        try:
            result = work(cur)
            self.__conn.commit()
        except Exception:
            self.__conn.rollback()
            raise
        else:
            return result
        finally:
            cur.close()

    @staticmethod
    def _hash(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()

    def set_password(self, username, password):
        salt = os.urandom(16).hex()
        self.execute("INSERT INTO pengguna(username,salt,sandi) VALUES(?,?,?) "
                     "ON CONFLICT(username) DO UPDATE SET salt=excluded.salt, sandi=excluded.sandi",
                     (username, salt, self._hash(password, salt)))

    def login(self, username, password):
        if not self.query("SELECT 1 FROM pengguna LIMIT 1"):
            self.set_password("admin", "admin123")
        row = self.query("SELECT salt,sandi FROM pengguna WHERE username=?", (username,))
        return bool(row) and self._hash(password, row[0][0]) == row[0][1]