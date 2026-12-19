"""Model OOP: abstraksi (BaseModel), pewarisan, polimorfisme, enkapsulasi."""
import secrets
from abc import ABC, abstractmethod
from collections import Counter
from datetime import date, datetime, timedelta

from database import Database, hash_password


class BaseModel(ABC):
    """Kelas induk abstrak: seluruh operasi CRUD ada di sini, anak kelas hanya mendefinisikan tabelnya."""
    TABLE = ""
    FIELDS: list = []
    SELECT = None  # query tampilan (JOIN) opsional

    def __init__(self, **data):
        self.id = data.get("id")
        self._data = {f: data.get(f) for f in self.FIELDS}  # enkapsulasi data

    def __getattr__(self, name):
        data = self.__dict__.get("_data", {})
        if name in data:
            return data[name]
        raise AttributeError(name)

    def as_dict(self):
        return dict(self._data)

    def apply_form(self, values: dict):
        for k, v in values.items():
            if k in self._data:
                self._data[k] = v

    @abstractmethod
    def validate(self):
        """Setiap model punya aturan validasi sendiri (polimorfisme)."""

    # ---- CREATE / UPDATE ----
    def save(self):
        self.validate()
        db = Database()
        cols = list(self.FIELDS)
        vals = [self._data[c] for c in cols]
        try:
            if self.id is None:
                cur = db.execute(f"INSERT INTO {self.TABLE}({','.join(cols)}) VALUES({','.join('?' * len(cols))})", vals)
                self.id = cur.lastrowid
            else:
                db.execute(f"UPDATE {self.TABLE} SET {','.join(c + '=?' for c in cols)} WHERE id=?", vals + [self.id])
        except Database.IntegrityErrors:
            raise ValueError("Data duplikat atau tidak valid (nama/username sudah dipakai).")
        return self

    # ---- DELETE ----
    def delete(self):
        try:
            Database().execute(f"DELETE FROM {self.TABLE} WHERE id=?", (self.id,))
        except Database.IntegrityErrors:
            raise ValueError("Data tidak bisa dihapus karena sudah dipakai di tabel transaksi.")

    # ---- READ ----
    @classmethod
    def find(cls, id_):
        rows = Database().query(f"SELECT * FROM {cls.TABLE} WHERE id=?", (id_,))
        return cls(**rows[0]) if rows else None

    @classmethod
    def rows(cls, search=""):
        sql = cls.SELECT or f"SELECT * FROM {cls.TABLE}"
        data = Database().query(sql)
        s = search.strip().lower()
        if s:
            data = [r for r in data if any(s in str(v).lower() for v in r.values())]
        return data


# ======================= TABEL MASTER =======================
class User(BaseModel):
    TABLE = "master_user"
    FIELDS = ["username", "nama", "password_hash", "salt", "role"]
    SELECT = "SELECT id, username, nama, role FROM master_user ORDER BY id"

    @property
    def is_admin(self):
        return self.role == "admin"

    def set_password(self, raw: str):
        salt = secrets.token_hex(8)
        self._data["salt"] = salt
        self._data["password_hash"] = hash_password(raw, salt)

    def apply_form(self, values):
        values = dict(values)
        pw = values.pop("password", "")
        super().apply_form(values)
        if pw:
            self.set_password(pw)

    def validate(self):
        if len((self.username or "").strip()) < 3:
            raise ValueError("Username minimal 3 karakter.")
        if not (self.nama or "").strip():
            raise ValueError("Nama wajib diisi.")
        if self.role not in ("admin", "user"):
            raise ValueError("Role tidak valid.")
        if not self.password_hash:
            raise ValueError("Password wajib diisi untuk pengguna baru.")

    @classmethod
    def authenticate(cls, username, password):
        rows = Database().query("SELECT * FROM master_user WHERE username=?", (username.strip(),))
        if rows and rows[0]["password_hash"] == hash_password(password, rows[0]["salt"]):
            return cls(**rows[0])
        return None

    @classmethod
    def register(cls, username, nama, password):
        if len(password) < 6:
            raise ValueError("Password minimal 6 karakter.")
        u = cls(username=username, nama=nama, role="user")
        u.set_password(password)
        return u.save()


class JenisKulit(BaseModel):
    TABLE = "master_jenis_kulit"
    FIELDS = ["nama", "deskripsi"]

    def validate(self):
        if not (self.nama or "").strip():
            raise ValueError("Nama jenis kulit wajib diisi.")


class Masalah(BaseModel):
    TABLE = "master_masalah"
    FIELDS = ["nama", "bobot"]

    def validate(self):
        if not (self.nama or "").strip():
            raise ValueError("Nama masalah wajib diisi.")
        if not 1 <= int(self.bobot or 0) <= 50:
            raise ValueError("Bobot harus antara 1 dan 50.")


class Produk(BaseModel):
    TABLE = "master_produk"
    FIELDS = ["nama", "kategori", "jenis_kulit_id", "masalah_id", "harga", "deskripsi"]
    SELECT = ("SELECT p.id, p.nama, p.kategori, IFNULL(j.nama,'Semua') AS jenis_kulit, "
              "IFNULL(m.nama,'Umum') AS masalah, p.harga, p.deskripsi FROM master_produk p "
              "LEFT JOIN master_jenis_kulit j ON j.id=p.jenis_kulit_id "
              "LEFT JOIN master_masalah m ON m.id=p.masalah_id ORDER BY p.id")

    def validate(self):
        if not (self.nama or "").strip():
            raise ValueError("Nama produk wajib diisi.")
        if int(self.harga or 0) < 0:
            raise ValueError("Harga tidak boleh negatif.")


class Rutinitas(BaseModel):
    TABLE = "master_rutinitas"
    FIELDS = ["nama", "waktu", "urutan"]
    SELECT = ("SELECT * FROM master_rutinitas ORDER BY CASE waktu WHEN 'Pagi' THEN 0 ELSE 1 END, urutan")

    def validate(self):
        if not (self.nama or "").strip():
            raise ValueError("Nama langkah wajib diisi.")
        if self.waktu not in ("Pagi", "Malam"):
            raise ValueError("Waktu harus Pagi atau Malam.")


# ======================= TABEL TRANSAKSI =======================
class Checkin(BaseModel):
    """Transaksi: centang langkah rutinitas harian oleh pengguna."""
    TABLE = "trx_checkin"
    FIELDS = ["user_id", "rutinitas_id", "tanggal"]

    def __init__(self, **d):
        if not d.get("tanggal"):
            d["tanggal"] = date.today().isoformat()
        super().__init__(**d)

    def validate(self):
        pass

    @classmethod
    def hari_ini(cls, user_id):
        rows = Database().query("SELECT rutinitas_id FROM trx_checkin WHERE user_id=? AND tanggal=?",
                                (user_id, date.today().isoformat()))
        return {r["rutinitas_id"] for r in rows}

    @classmethod
    def toggle(cls, user_id, rutinitas_id, on):
        if on:
            try:
                cls(user_id=user_id, rutinitas_id=rutinitas_id).save()
            except ValueError:
                pass
        else:
            Database().execute("DELETE FROM trx_checkin WHERE user_id=? AND rutinitas_id=? AND tanggal=?",
                               (user_id, rutinitas_id, date.today().isoformat()))

    @classmethod
    def streak(cls, user_id):
        days = {r["tanggal"] for r in Database().query(
            "SELECT DISTINCT tanggal FROM trx_checkin WHERE user_id=?", (user_id,))}
        d = date.today()
        if d.isoformat() not in days:
            d -= timedelta(days=1)
        n = 0
        while d.isoformat() in days:
            n += 1
            d -= timedelta(days=1)
        return n



class Analisis(BaseModel):
    TABLE = "trx_analisis"
    FIELDS = ["user_id", "jenis_kulit_id", "skor", "catatan", "tanggal"]

    def __init__(self, **d):
        if not d.get("tanggal"):
            d["tanggal"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        super().__init__(**d)

    SELECT = ("SELECT a.id, a.tanggal, a.user_id, u.nama AS pengguna, j.nama AS jenis_kulit, a.skor, "
              "IFNULL(a.catatan,'') AS catatan FROM trx_analisis a "
              "JOIN master_user u ON u.id=a.user_id JOIN master_jenis_kulit j ON j.id=a.jenis_kulit_id "
              "ORDER BY a.id DESC")

    def validate(self):
        if not 0 <= int(self.skor) <= 100:
            raise ValueError("Skor harus 0-100.")

    @classmethod
    def tren(cls, user_id=None, n=7):
        sql = "SELECT skor FROM trx_analisis" + (" WHERE user_id=?" if user_id else "") + " ORDER BY id DESC LIMIT ?"
        rows = Database().query(sql, ([user_id] if user_id else []) + [n])
        return [r["skor"] for r in reversed(rows)]

    def masalah_list(self):
        return [r["nama"] for r in Database().query(
            "SELECT m.nama FROM trx_analisis_masalah t JOIN master_masalah m ON m.id=t.masalah_id "
            "WHERE t.analisis_id=?", (self.id,))]

    def rekomendasi_list(self):
        return Database().query(
            "SELECT p.nama, p.kategori, p.harga FROM trx_rekomendasi r JOIN master_produk p ON p.id=r.produk_id "
            "WHERE r.analisis_id=?", (self.id,))


class AnalisisService:
    """Logika bisnis (service class): menentukan jenis kulit, skor, dan rekomendasi."""

    @staticmethod
    def tentukan_jenis(jawaban):
        if "Sensitif" in jawaban:
            return "Sensitif"
        hitung = Counter(j for j in jawaban if j)
        urutan = ["Normal", "Kering", "Kombinasi", "Berminyak"]
        return max(urutan, key=lambda n: (hitung.get(n, 0), -urutan.index(n)))

    @staticmethod
    def hitung_skor(masalah_ids):
        if not masalah_ids:
            return 95
        q = ",".join("?" * len(masalah_ids))
        total = Database().scalar(f"SELECT SUM(bobot) FROM master_masalah WHERE id IN ({q})", list(masalah_ids)) or 0
        return max(10, 100 - int(total))

    @classmethod
    def proses(cls, user_id, jawaban, masalah_ids, catatan=""):
        db = Database()
        nama_jenis = cls.tentukan_jenis(jawaban)
        jenis_id = db.scalar("SELECT id FROM master_jenis_kulit WHERE nama=?", (nama_jenis,))
        a = Analisis(user_id=user_id, jenis_kulit_id=jenis_id, skor=cls.hitung_skor(masalah_ids), catatan=catatan).save()
        for m in masalah_ids:
            db.execute("INSERT INTO trx_analisis_masalah(analisis_id,masalah_id) VALUES(?,?)", (a.id, m))
        q = ",".join("?" * len(masalah_ids)) if masalah_ids else "NULL"
        sql = ("SELECT id FROM master_produk WHERE (jenis_kulit_id=? OR jenis_kulit_id IS NULL) "
               f"AND (masalah_id IS NULL OR masalah_id IN ({q})) ORDER BY masalah_id IS NULL, id LIMIT 6")
        for r in db.query(sql, [jenis_id] + list(masalah_ids)):
            db.execute("INSERT INTO trx_rekomendasi(analisis_id,produk_id) VALUES(?,?)", (a.id, r["id"]))
        return a, nama_jenis
