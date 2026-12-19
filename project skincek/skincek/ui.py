from datetime import date, datetime, timedelta
from PySide6.QtCore import QTimer, QTime, QSettings
from PySide6.QtGui import QPainter, QPen, QTextCharFormat
from PySide6.QtWidgets import QCalendarWidget, QTimeEdit
from PySide6.QtCore import QRectF
"""Halaman-halaman aplikasi (View). Setiap halaman mewarisi BasePage."""
from dataclasses import dataclass
from typing import Callable, Optional
import json
from PySide6.QtCore import Qt, Signal, QSettings
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QTableWidget,
                               QTableWidgetItem, QHeaderView, QDialog, QFormLayout, QComboBox, QSpinBox,
                               QPlainTextEdit, QMessageBox, QStackedWidget, QButtonGroup, QRadioButton,
                               QCheckBox, QScrollArea, QFrame, QGridLayout, QInputDialog, QAbstractItemView)

from database import Database
from datetime import date, datetime, timedelta
from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QProgressBar
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFileDialog
from models import User, JenisKulit, Masalah, Produk, Analisis, AnalisisService, Rutinitas, Checkin
from widgets import (Mascot, ScoreRing, fade_in, count_up, HeartsFrame, SkorChart, Speaker, export_pdf,
                     LottieWidget, VoiceInput, cocokkan_masalah)

QSS = """
* { font-family: 'Nunito','Segoe UI','Poppins',sans-serif; font-size: 14px; color: #4A2040; }
QWidget#root, QWidget#page { background: #FFF0F6; }
QLabel#title { font-size: 26px; font-weight: 800; }
QLabel#sub { color: #B08AA0; }
QFrame#card { background: white; border-radius: 24px; border: 1px solid #FFD6E7; }
QPushButton { background: #FF7EB6; color: white; border: none; border-radius: 14px; padding: 10px 20px; font-weight: 700; }
QPushButton:hover { background: #F2639F; }
QPushButton#danger { background: #F0506E; } QPushButton#danger:hover { background: #D63D5A; }
QPushButton#ghost { background: #FFE3EF; color: #C2185B; } QPushButton#ghost:hover { background: #FFD0E4; }
QPushButton#nav { background: transparent; color: #FFEAF4; text-align: left; padding: 12px 18px; border-radius: 14px; font-weight: 700; }
QPushButton#nav:hover { background: rgba(255,255,255,0.18); }
QPushButton#nav:checked { background: white; color: #C2185B; }
QFrame#sidebar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFA6CF,stop:1 #E8559A); border-radius: 0; }
QFrame#sidebar QLabel { color: white; }
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit { background: white; border: 2px solid #FFD6E7; border-radius: 12px; padding: 8px 12px; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus { border-color: #FF7EB6; }
QTableWidget { background: white; border: 1px solid #FFD6E7; border-radius: 16px; gridline-color: #FFE9F2; selection-background-color: #FFD9EA; selection-color: #C2185B; }
QHeaderView::section { background: #FFE3EF; border: none; padding: 10px; font-weight: 800; }
QRadioButton, QCheckBox { spacing: 8px; padding: 3px; }
QScrollArea { border: none; background: transparent; }
QProgressBar { background:#FFE3EF; border-radius:11px; min-height:22px; text-align:center; font-weight:700; }
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #FFA6CF,stop:1 #FF5C9A); border-radius:11px; }
"""


def card() -> QFrame:
    f = QFrame()
    f.setObjectName("card")
    return f


def msg_error(parent, text):
    QMessageBox.warning(parent, "Oops", text)


class BasePage(QWidget):
    """Kelas dasar halaman: judul + hook refresh() yang di-override tiap halaman (polimorfisme)."""

    def __init__(self, title, subtitle=""):
        super().__init__()
        self.setObjectName("page")
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(32, 28, 32, 24)
        t = QLabel(title)
        t.setObjectName("title")
        s = QLabel(subtitle)
        s.setObjectName("sub")
        self.header = QHBoxLayout()
        left = QVBoxLayout()
        left.addWidget(t)
        left.addWidget(s)
        self.header.addLayout(left)
        self.header.addStretch()
        self.root.addLayout(self.header)

    def refresh(self):
        pass


# ---------------- Form & CRUD generik ----------------
@dataclass
class Field:
    key: str
    label: str
    kind: str = "text"            # text | multiline | int | combo | password
    options: Optional[Callable] = None
    allow_none: bool = False


class FormDialog(QDialog):
    def __init__(self, parent, title, fields, values=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        self.setStyleSheet(QSS + "QDialog{background:#FFF0F6;}")
        self.fields, self.widgets = fields, {}
        lay = QVBoxLayout(self)
        head = QLabel(title)
        head.setObjectName("title")
        lay.addWidget(head)
        form = QFormLayout()
        values = values or {}
        for f in fields:
            w = self._make(f)
            self._set(w, f, values.get(f.key))
            self.widgets[f.key] = w
            form.addRow(f.label, w)
        lay.addLayout(form)
        row = QHBoxLayout()
        row.addStretch()
        cancel = QPushButton("Batal")
        cancel.setObjectName("ghost")
        cancel.clicked.connect(self.reject)
        ok = QPushButton("Simpan")
        ok.clicked.connect(self.accept)
        row.addWidget(cancel)
        row.addWidget(ok)
        lay.addLayout(row)

    def _make(self, f):
        if f.kind == "int":
            w = QSpinBox()
            w.setMaximum(2_000_000_000)
        elif f.kind == "multiline":
            w = QPlainTextEdit()
            w.setFixedHeight(80)
        elif f.kind == "combo":
            w = QComboBox()
            if f.allow_none:
                w.addItem("(Semua / Umum)", None)
            for v, label in f.options():
                w.addItem(label, v)
        else:
            w = QLineEdit()
            if f.kind == "password":
                w.setEchoMode(QLineEdit.Password)
                w.setPlaceholderText("Kosongkan jika tidak diubah")
        return w

    def _set(self, w, f, v):
        if v is None:
            return
        if f.kind == "int":
            w.setValue(int(v))
        elif f.kind == "multiline":
            w.setPlainText(str(v))
        elif f.kind == "combo":
            i = w.findData(v)
            w.setCurrentIndex(max(i, 0))
        elif f.kind != "password":
            w.setText(str(v))

    def values(self):
        out = {}
        for f in self.fields:
            w = self.widgets[f.key]
            out[f.key] = (w.value() if f.kind == "int" else w.toPlainText() if f.kind == "multiline"
                          else w.currentData() if f.kind == "combo" else w.text().strip())
        return out


class CrudPage(BasePage):
    """Halaman CRUD generik: dipakai ulang oleh semua tabel master (reusability lewat pewarisan & komposisi)."""

    def __init__(self, model, title, subtitle, fields, columns, editable=True):
        super().__init__(title, subtitle)
        self.model, self.fields, self.columns, self.editable = model, fields, columns, editable
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Cari data…")
        self.search.setFixedWidth(240)
        self.search.textChanged.connect(self.refresh)
        self.header.addWidget(self.search)
        if editable:
            for text, name, fn in [("＋ Tambah", "", self.add), ("✎ Ubah", "ghost", self.edit), ("🗑 Hapus", "danger", self.remove)]:
                b = QPushButton(text)
                if name:
                    b.setObjectName(name)
                b.clicked.connect(fn)
                self.header.addWidget(b)
        self.table = QTableWidget(0, len(columns))
        self.table.setHorizontalHeaderLabels([c[1] for c in columns])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        if editable:
            self.table.doubleClicked.connect(self.edit)
        self.root.addWidget(self.table)

    def refresh(self):
        rows = self.model.rows(self.search.text())
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, (key, _) in enumerate(self.columns):
                val = row.get(key, "")
                if key == "harga":
                    val = f"Rp {int(val):,}".replace(",", ".")
                it = QTableWidgetItem(str(val))
                if c == 0:
                    it.setData(Qt.UserRole, row["id"])
                self.table.setItem(r, c, it)

    def _selected(self):
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.information(self, "Pilih data", "Pilih salah satu baris dulu ya.")
            return None
        return self.table.item(r, 0).data(Qt.UserRole)

    def _save(self, obj, values):
        try:
            obj.apply_form(values)
            obj.save()
        except ValueError as e:
            msg_error(self, str(e))
            return
        self.refresh()

    def add(self):
        dlg = FormDialog(self, "Tambah Data", self.fields)
        if dlg.exec():
            self._save(self.model(), dlg.values())

    def edit(self, *_):
        id_ = self._selected()
        if id_ is None:
            return
        obj = self.model.find(id_)
        dlg = FormDialog(self, "Ubah Data", self.fields, obj.as_dict())
        if dlg.exec():
            self._save(obj, dlg.values())

    def remove(self):
        id_ = self._selected()
        if id_ is None:
            return
        if QMessageBox.question(self, "Hapus", "Yakin hapus data ini?") == QMessageBox.Yes:
            try:
                self.model.find(id_).delete()
            except ValueError as e:
                msg_error(self, str(e))
            self.refresh()



# ================= KATALOG PRODUK MODERN =================

class ProdukPage(BasePage):

    def __init__(self, user=None):
        super().__init__(
            "Katalog Produk ✨",
            "Temukan produk skincare yang sesuai dengan kulitmu."
        )

        self.user = user
        self.settings = QSettings("SkinCek", "Produk")
        self.favorit = set(
            str(self.settings.value("favorit", "")).split("|")
        )
        self.hanya_favorit = False
        self.kategori_aktif = "Semua"

        # ================= FAVORIT =================

        self.btn_favorit = QPushButton("♡ Favorit")
        self.btn_favorit.setObjectName("ghost")
        self.btn_favorit.clicked.connect(self.toggle_filter_favorit)

        self.header.addWidget(self.btn_favorit)

        # ================= KATEGORI =================

        kategori_box = card()
        kategori_layout = QHBoxLayout(kategori_box)

        self.kategori_btn = {}

        kategori = [
            ("🌸 Semua", "Semua"),
            ("🧴 Cleanser", "Cleanser"),
            ("💧 Toner", "Toner"),
            ("✨ Serum", "Serum"),
            ("💗 Moisturizer", "Moisturizer"),
            ("☀️ Sunscreen", "Sunscreen"),
            ("🎀 Masker", "Masker")
        ]

        for teks, nilai in kategori:

            btn = QPushButton(teks)
            btn.setObjectName("ghost")
            btn.clicked.connect(
                lambda checked=False, k=nilai:
                self.pilih_kategori(k)
            )

            kategori_layout.addWidget(btn)
            self.kategori_btn[nilai] = btn

        self.root.addWidget(kategori_box)

        # ================= PENCARIAN =================

        filter_layout = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Cari produk skincare...")
        self.search.textChanged.connect(self.tampilkan_produk)

        filter_layout.addWidget(self.search, 2)

        self.filter_jenis = QComboBox()
        self.filter_jenis.addItem("Semua Jenis Kulit")

        jenis = [
            "Normal", "Kering", "Berminyak",
            "Kombinasi", "Sensitif"
        ]

        self.filter_jenis.addItems(jenis)
        self.filter_jenis.currentIndexChanged.connect(
            self.tampilkan_produk
        )

        filter_layout.addWidget(self.filter_jenis)

        self.filter_masalah = QComboBox()
        self.filter_masalah.addItem("Semua Masalah Kulit")
        self.filter_masalah.currentIndexChanged.connect(
            self.tampilkan_produk
        )

        filter_layout.addWidget(self.filter_masalah)

        reset = QPushButton("↻ Reset")
        reset.clicked.connect(self.reset_filter)
        filter_layout.addWidget(reset)

        self.root.addLayout(filter_layout)

        # ================= KONTEN UTAMA =================

        body = QHBoxLayout()

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.container.setObjectName("page")

        self.grid = QGridLayout(self.container)
        self.grid.setSpacing(12)
        self.grid.setAlignment(Qt.AlignTop)

        self.scroll.setWidget(self.container)

        body.addWidget(self.scroll, 3)

        # ================= PANEL KANAN =================

        panel = QVBoxLayout()

        rekom_card = card()
        rv = QVBoxLayout(rekom_card)

        judul = QLabel("💖 Rekomendasi Untukmu")
        judul.setStyleSheet(
            "font-size:18px;font-weight:800;color:#C2185B;"
        )

        rv.addWidget(judul)

        self.rekom_label = QLabel(
            "Lakukan cek kulit untuk mendapatkan rekomendasi."
        )

        self.rekom_label.setWordWrap(True)
        rv.addWidget(self.rekom_label)

        panel.addWidget(rekom_card)

        # ================= TIPS =================

        tips_card = card()
        tv = QVBoxLayout(tips_card)

        tips_title = QLabel("💡 Tips Memilih Produk")
        tips_title.setStyleSheet(
            "font-size:18px;font-weight:800;color:#C2185B;"
        )

        tv.addWidget(tips_title)

        tips = QLabel(
            "✅ Sesuaikan dengan jenis kulitmu.\n\n"
            "✅ Pilih produk sesuai kebutuhan.\n\n"
            "✅ Perhatikan kandungan bahan aktif.\n\n"
            "✅ Coba produk baru secara bertahap."
        )

        tips.setWordWrap(True)
        tv.addWidget(tips)

        panel.addWidget(tips_card)
        panel.addStretch()

        body.addLayout(panel, 1)

        self.root.addLayout(body, 1)

    # ================= PILIH KATEGORI =================

    def pilih_kategori(self, kategori):
        self.kategori_aktif = kategori
        self.tampilkan_produk()

    # ================= FAVORIT =================

    def toggle_favorit(self, nama):

        if nama in self.favorit:
            self.favorit.remove(nama)
        else:
            self.favorit.add(nama)

        self.settings.setValue(
            "favorit",
            "|".join(sorted(self.favorit))
        )

        self.tampilkan_produk()

    def toggle_filter_favorit(self):

        self.hanya_favorit = not self.hanya_favorit
        self.tampilkan_produk()

    # ================= RESET =================

    def reset_filter(self):

        self.search.clear()
        self.filter_jenis.setCurrentIndex(0)
        self.filter_masalah.setCurrentIndex(0)

        self.kategori_aktif = "Semua"
        self.hanya_favorit = False

        self.tampilkan_produk()

    # ================= REFRESH =================

    def refresh(self):

        self.filter_masalah.blockSignals(True)
        self.filter_masalah.clear()
        self.filter_masalah.addItem("Semua Masalah Kulit")

        for m in Masalah.rows():
            self.filter_masalah.addItem(m["nama"])

        self.filter_masalah.blockSignals(False)

        self.tampilkan_produk()
        self.update_rekomendasi()

     # ================= TAMPILKAN PRODUK =================

    def tampilkan_produk(self, *_):

        from pathlib import Path
        from PySide6.QtGui import QPixmap

        # Folder gambar skincare
        folder_gambar = (
            Path(__file__).resolve().parent
            / "assets"
            / "produk"
        )

        # Gambar berdasarkan kategori
        gambar_produk = {
            "cleanser": "cleanser",
            "toner": "toner",
            "serum": "serum",
            "moisturizer": "moisturizer",
            "sunscreen": "sunscreen",
            "masker": "masker"
        }

        # ================= HAPUS KARTU LAMA =================

        while self.grid.count():

            item = self.grid.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        # ================= FILTER =================

        keyword = self.search.text().lower().strip()

        jenis = self.filter_jenis.currentText()
        masalah = self.filter_masalah.currentText()

        hasil = []

        for p in Produk.rows():

            nama = str(p.get("nama", ""))
            kategori = str(p.get("kategori", ""))
            jenis_produk = str(
                p.get("jenis_kulit") or "Semua"
            )
            masalah_produk = str(
                p.get("masalah") or "Umum"
            )

            teks_pencarian = (
                nama + " " +
                kategori + " " +
                str(p.get("deskripsi") or "")
            ).lower()

            if keyword not in teks_pencarian:
                continue

            if (
                self.kategori_aktif != "Semua"
                and kategori != self.kategori_aktif
            ):
                continue

            if jenis != "Semua Jenis Kulit":

                if jenis_produk not in (
                    jenis, "Semua", "None", ""
                ):
                    continue

            if masalah != "Semua Masalah Kulit":

                if masalah_produk not in (
                    masalah, "Umum", "None", ""
                ):
                    continue

            if self.hanya_favorit and nama not in self.favorit:
                continue

            hasil.append(p)

        self.btn_favorit.setText(
            f"{'♥' if self.hanya_favorit else '♡'} "
            f"Favorit ({len(self.favorit - {''})})"
        )

        # ================= PRODUK KOSONG =================

        if not hasil:

            kosong = QLabel(
                "🌸 Produk tidak ditemukan."
            )

            kosong.setAlignment(Qt.AlignCenter)

            self.grid.addWidget(kosong, 0, 0)
            return

        # ================= KARTU PRODUK =================

        for i, p in enumerate(hasil):

            nama = str(p.get("nama", "Produk"))
            kategori = str(p.get("kategori", ""))

            produk_card = card()

            layout = QVBoxLayout(produk_card)
            layout.setSpacing(8)

                  # ================= IKON PRODUK =================

            ikon = {
                "Cleanser": "🧴",
                "Toner": "💧",
                "Serum": "✨",
                "Moisturizer": "💗",
                "Sunscreen": "☀️",
                "Masker": "🎀"
            }

            gambar = QLabel(ikon.get(kategori, "🛍️"))
            gambar.setAlignment(Qt.AlignCenter)
            gambar.setFixedHeight(160)

            gambar.setStyleSheet("""
                font-size:60px;
                background:#FFF7FB;
                border-radius:15px;
                padding:12px;
            """)

            layout.addWidget(gambar)

            # ================= NAMA PRODUK =================

            nama_label = QLabel(nama)

            nama_label.setWordWrap(True)

            nama_label.setStyleSheet("""
                font-size:16px;
                font-weight:800;
                color:#4A2040;
            """)

            layout.addWidget(nama_label)

            # ================= KATEGORI =================

            kategori_label = QLabel(kategori)

            kategori_label.setStyleSheet("""
                color:#E8559A;
                font-weight:700;
                background:#FFE3EF;
                border-radius:8px;
                padding:5px;
            """)

            layout.addWidget(kategori_label)

            # ================= DESKRIPSI =================

            deskripsi = str(
                p.get("deskripsi") or ""
            )

            preview = deskripsi[:90]

            if len(deskripsi) > 90:
                preview += "..."

            desc_label = QLabel(preview)

            desc_label.setWordWrap(True)
            desc_label.setMinimumHeight(45)

            layout.addWidget(desc_label)

            # ================= HARGA =================

            harga = int(
                p.get("harga") or 0
            )

            harga_label = QLabel(
                f"Rp {harga:,}".replace(",", ".")
            )

            harga_label.setStyleSheet("""
                font-size:17px;
                font-weight:800;
                color:#C2185B;
            """)

            layout.addWidget(harga_label)

            # ================= TOMBOL =================

            tombol = QHBoxLayout()

            detail = QPushButton(
                "👁 Lihat Detail"
            )

            detail.clicked.connect(
                lambda checked=False, data=p:
                self.detail_produk(data)
            )

            favorit = QPushButton(
                "♥" if nama in self.favorit else "♡"
            )

            favorit.setObjectName("ghost")
            favorit.setFixedWidth(48)

            favorit.clicked.connect(
                lambda checked=False, n=nama:
                self.toggle_favorit(n)
            )

            tombol.addWidget(detail)
            tombol.addWidget(favorit)

            layout.addLayout(tombol)

            # ================= TAMPILKAN KARTU =================

            self.grid.addWidget(
                produk_card,
                i // 3,
                i % 3
            )

    # ================= DETAIL PRODUK =================

    def detail_produk(self, produk):

        nama = produk.get("nama", "-")
        kategori = produk.get("kategori", "-")

        jenis = produk.get("jenis_kulit") or "Semua"
        masalah = produk.get("masalah") or "Umum"

        harga = int(produk.get("harga") or 0)

        deskripsi = produk.get("deskripsi") or (
            "Belum ada deskripsi produk."
        )

        QMessageBox.information(
            self,
            "💗 Detail Produk",
            f"🧴 {nama}\n\n"
            f"Kategori: {kategori}\n"
            f"Jenis kulit: {jenis}\n"
            f"Masalah kulit: {masalah}\n"
            f"Harga: Rp {harga:,}\n\n"
            f"Deskripsi:\n{deskripsi}".replace(
                f"Rp {harga:,}",
                f"Rp {harga:,}".replace(",", ".")
            )
        )

    # ================= REKOMENDASI =================

    def update_rekomendasi(self):

        self.rekom_label.setText(
            "Lakukan cek kulit untuk mendapatkan rekomendasi. 🌸"
        )

        if self.user is None:
            return

        rows = [
            r for r in Analisis.rows()
            if r.get("user_id") == self.user.id
        ]

        if not rows:
            return

        rows.sort(
            key=lambda r: str(r.get("tanggal", "")),
            reverse=True
        )

        try:
            analisis = Analisis.find(rows[0]["id"])

            rekomendasi = analisis.rekomendasi_list()

            if rekomendasi:

                teks = "\n\n".join(
                    "💗 " + str(p["nama"])
                    for p in rekomendasi[:5]
                )

                self.rekom_label.setText(
                    "Berdasarkan pemeriksaan terakhirmu:\n\n"
                    + teks
                )

        except (ValueError, AttributeError, KeyError, TypeError):
            self.rekom_label.setText(
                "Rekomendasi belum tersedia."
            )
def make_master_pages(editable):
    jk_opts = lambda: [(r["id"], r["nama"]) for r in JenisKulit.rows()]
    ms_opts = lambda: [(r["id"], r["nama"]) for r in Masalah.rows()]
    kat = lambda: [(k, k) for k in ["Cleanser", "Toner", "Serum", "Moisturizer", "Sunscreen", "Masker"]]
    produk = CrudPage(Produk, "Katalog Produk", "Master produk skincare" if editable else "Daftar produk skincare",
                      [Field("nama", "Nama produk"), Field("kategori", "Kategori", "combo", kat),
                       Field("jenis_kulit_id", "Cocok untuk", "combo", jk_opts, True),
                       Field("masalah_id", "Mengatasi", "combo", ms_opts, True),
                       Field("harga", "Harga (Rp)", "int"), Field("deskripsi", "Deskripsi", "multiline")],
                      [("nama", "Produk"), ("kategori", "Kategori"), ("jenis_kulit", "Jenis kulit"),
                       ("masalah", "Masalah"), ("harga", "Harga")], editable)
    if not editable:
        return {"produk": ProdukPage()}

    return {
        "produk": produk,
        "jenis": CrudPage(JenisKulit, "Jenis Kulit", "Master jenis kulit",
                          [Field("nama", "Nama"), Field("deskripsi", "Deskripsi", "multiline")],
                          [("nama", "Jenis kulit"), ("deskripsi", "Deskripsi")]),
        "masalah": CrudPage(Masalah, "Masalah Kulit", "Master masalah & bobot pengurang skor",
                            [Field("nama", "Nama"), Field("bobot", "Bobot (1-50)", "int")],
                            [("nama", "Masalah"), ("bobot", "Bobot")]),
        "rutin": CrudPage(Rutinitas, "Langkah Rutinitas", "Master langkah skincare pagi & malam",
                          [Field("nama", "Nama langkah"),
                           Field("waktu", "Waktu", "combo", lambda: [("Pagi", "Pagi ☀️"), ("Malam", "Malam 🌙")]),
                           Field("urutan", "Urutan", "int")],
                          [("waktu", "Waktu"), ("urutan", "Urutan"), ("nama", "Langkah")]),
        "user": CrudPage(User, "Pengguna", "Master pengguna aplikasi",
                         [Field("username", "Username"), Field("nama", "Nama lengkap"),
                          Field("password", "Password", "password"),
                          Field("role", "Role", "combo", lambda: [("user", "User"), ("admin", "Admin")])],
                         [("username", "Username"), ("nama", "Nama"), ("role", "Role")]),
    }


# ---------------- Dashboard ----------------
class ProgressCircle(QWidget):
    def __init__(self):
        super().__init__()
        self.persen = 0
        self.setFixedSize(150, 150)

    def setValue(self, persen):
        self.persen = max(0, min(100, int(persen)))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(15, 15, 120, 120)

        pen = QPen(QColor("#F8D5E6"), 17)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 0, 360 * 16)

        pen.setColor(QColor("#F43F91"))
        painter.setPen(pen)
        painter.drawArc(
            rect,
            90 * 16,
            -int(360 * 16 * self.persen / 100)
        )

        painter.setPen(QColor("#4A2040"))
        font = painter.font()
        font.setPointSize(20)
        font.setBold(True)
        painter.setFont(font)

        painter.drawText(
            self.rect(),
            Qt.AlignCenter,
            f"{self.persen}%"
        )
class DashboardPage(BasePage):

    def __init__(self, user, go_cek,
                 go_rutinitas=None,
                 go_produk=None,
                 go_riwayat=None):

        super().__init__(
            f"Halo, {user.nama.split()[0]}! 🌸",
            "Yuk pantau kesehatan kulitmu hari ini ✨"
        )

        self.user = user

        # Container utama Dashboard
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content.setObjectName("page")

        root = QVBoxLayout(content)
        root.setSpacing(16)

        # ==========================
        # BAGIAN ATAS
        # ==========================

        top = QHBoxLayout()
        top.setSpacing(16)

        # Statistik
        grid = QGridLayout()
        grid.setSpacing(10)

        self.labels = {}

        statistik = [
            ("total", "Total pemeriksaan 📋"),
            ("skor", "Skor terakhir 💖"),
            ("jenis", "Jenis kulit terakhir 🧴"),
            ("streak", "Streak rutinitas 🔥")
        ]

        for i, (key, text) in enumerate(statistik):

            c = card()
            layout = QVBoxLayout(c)

            angka = QLabel("-")
            angka.setStyleSheet(
                "font-size:30px;"
                "font-weight:800;"
                "color:#E8559A;"
            )

            layout.addWidget(angka)
            layout.addStretch()
            layout.addWidget(QLabel(text))

            self.labels[key] = angka

            grid.addWidget(c, i // 2, i % 2)

        top.addLayout(grid, 2)

        # ==========================
        # PROGRESS LINGKARAN
        # ==========================

        progress_card = card()
        progress_layout = QVBoxLayout(progress_card)

        judul = QLabel("🎯 Progress Rutinitas")
        judul.setStyleSheet(
            "font-size:17px;"
            "font-weight:800;"
            "color:#C2185B;"
        )

        progress_layout.addWidget(judul)

        self.progress_circle = ProgressCircle()

        progress_layout.addWidget(
            self.progress_circle,
            alignment=Qt.AlignCenter
        )

        self.progress_info = QLabel("0 dari 0 rutinitas")

        self.progress_info.setAlignment(Qt.AlignCenter)

        progress_layout.addWidget(self.progress_info)

        tombol_rutin = QPushButton("Lihat Rutinitas →")

        if go_rutinitas:
            tombol_rutin.clicked.connect(go_rutinitas)
        else:
            tombol_rutin.setEnabled(False)

        progress_layout.addWidget(tombol_rutin)

        top.addWidget(progress_card, 1)

        # ==========================
        # MASKOT DAN TIPS
        # ==========================

        mascot_area = HeartsFrame(
            QColor(255, 126, 182, 90)
        )

        mascot_layout = QVBoxLayout(mascot_area)

        mascot_layout.addWidget(
            Mascot(145),
            alignment=Qt.AlignCenter
        )

        tips = card()
        tips_layout = QVBoxLayout(tips)

        tips_label = QLabel(
            "<b>💡 Tips hari ini</b><br>"
            "Pakai sunscreen SPF 30+ setiap pagi, "
            "bahkan saat mendung ☁️"
        )

        tips_label.setWordWrap(True)

        tips_layout.addWidget(tips_label)
        mascot_layout.addWidget(tips)

        top.addWidget(mascot_area, 1)

        root.addLayout(top)

        # ==========================
        # GRAFIK DAN AKTIVITAS
        # ==========================

        middle = QHBoxLayout()
        middle.setSpacing(16)

        # Grafik
        grafik_card = card()
        grafik_layout = QVBoxLayout(grafik_card)

        grafik_layout.addWidget(
            QLabel("<b>📈 Tren skor kulit (7 terakhir)</b>")
        )

        self.chart = SkorChart()

        self.chart.setMinimumHeight(200)

        grafik_layout.addWidget(self.chart)

        middle.addWidget(grafik_card, 3)

        # Aktivitas terbaru
        aktivitas_card = card()
        aktivitas_layout = QVBoxLayout(aktivitas_card)

        aktivitas_judul = QLabel(
            "🕒 Aktivitas Terbaru"
        )

        aktivitas_judul.setStyleSheet(
            "font-size:17px;"
            "font-weight:800;"
            "color:#C2185B;"
        )

        aktivitas_layout.addWidget(aktivitas_judul)

        self.aktivitas_label = QLabel(
            "Belum ada aktivitas."
        )

        self.aktivitas_label.setWordWrap(True)
        self.aktivitas_label.setAlignment(
            Qt.AlignTop | Qt.AlignLeft
        )

        aktivitas_layout.addWidget(self.aktivitas_label)
        aktivitas_layout.addStretch()

        middle.addWidget(aktivitas_card, 2)

        root.addLayout(middle)

        # ==========================
        # MENU CEPAT
        # ==========================

        menu_card = card()
        menu_layout = QVBoxLayout(menu_card)

        menu_judul = QLabel("⚡ Menu Cepat")
        menu_judul.setStyleSheet(
            "font-size:17px;"
            "font-weight:800;"
            "color:#C2185B;"
        )

        menu_layout.addWidget(menu_judul)

        tombol_layout = QHBoxLayout()

        menu = [
            ("🔍 Cek Kulit", go_cek),
            ("✅ Isi Rutinitas", go_rutinitas),
            ("🛍️ Lihat Produk", go_produk),
            ("📈 Lihat Riwayat", go_riwayat)
        ]

        for nama, fungsi in menu:

            tombol = QPushButton(nama)
            tombol.setObjectName("ghost")

            if fungsi:
                tombol.clicked.connect(fungsi)
            else:
                tombol.setEnabled(False)

            tombol_layout.addWidget(tombol)

        menu_layout.addLayout(tombol_layout)

        root.addWidget(menu_card)

        # ==========================
        # TOMBOL CEK KULIT
        # ==========================

        btn = QPushButton("🧴 Mulai Cek Kulit")

        btn.clicked.connect(go_cek)

        btn.setStyleSheet(
            "font-size:16px;"
            "padding:14px;"
        )

        root.addWidget(btn)

        scroll.setWidget(content)

        self.root.addWidget(scroll)

    # ==========================
    # UPDATE DATA DASHBOARD
    # ==========================

    def refresh(self):

        rows = [
            r for r in Analisis.rows()
            if self.user.is_admin
            or r["user_id"] == self.user.id
        ]

        # Total pemeriksaan
        count_up(
            self.labels["total"],
            len(rows)
        )

        if rows:

            count_up(
                self.labels["skor"],
                rows[0]["skor"]
            )

            self.labels["jenis"].setText(
                str(rows[0]["jenis_kulit"])
            )

        else:

            self.labels["skor"].setText("-")
            self.labels["jenis"].setText("-")

        # Streak
        count_up(
            self.labels["streak"],
            Checkin.streak(self.user.id),
            " hari"
        )

        # Grafik
        self.chart.set_data(
            Analisis.tren(
                None if self.user.is_admin
                else self.user.id
            )
        )

        # ==========================
        # PROGRESS RUTINITAS
        # ==========================

        semua = Rutinitas.rows()
        selesai = Checkin.hari_ini(self.user.id)

        total = len(semua)

        jumlah = sum(
            1 for r in semua
            if r["id"] in selesai
        )

        persen = int(
            jumlah / total * 100
        ) if total else 0

        self.progress_circle.setValue(persen)

        self.progress_info.setText(
            f"{jumlah} dari {total} rutinitas"
        )

        # ==========================
        # AKTIVITAS TERBARU
        # ==========================

        aktivitas = []

        if rows:

            terakhir = rows[0]

            aktivitas.append(
                "🔍 Pemeriksaan kulit terakhir\n"
                f"Skor: {terakhir['skor']} "
                f"({terakhir['jenis_kulit']})"
            )

        if jumlah > 0:

            aktivitas.append(
                "✅ Rutinitas hari ini\n"
                f"{jumlah} dari {total} langkah selesai"
            )

        if not aktivitas:

            aktivitas.append(
                "Belum ada aktivitas.\n"
                "Yuk mulai cek kulit! 🌸"
            )

        self.aktivitas_label.setText(
            "\n\n".join(aktivitas)
        )
# ================= RUTINITAS HARIAN =================

class RutinitasPage(BasePage):

    def __init__(self, user):
        super().__init__(
            "Rutinitas Harian 🌸",
            "Kelola dan catat rutinitas skincare-mu setiap hari."
        )

        self.user = user

        self.settings = QSettings("SkinCek", "Rutinitas")
        self.checks = []

        # Menyimpan tanggal selesai mulai dari penggunaan fitur ini
        self.riwayat_key = f"selesai/{user.id}"

        # ================= AREA SCROLL =================

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        container = QWidget()
        container.setObjectName("page")

        root = QVBoxLayout(container)
        root.setSpacing(16)

        # ================= STATISTIK =================

        statistik = QHBoxLayout()

        # Kartu progress
        progress_card = card()
        progress_layout = QVBoxLayout(progress_card)

        progress_title = QLabel("🎯 Progress Hari Ini")
        progress_title.setStyleSheet(
            "font-size:18px;font-weight:800;color:#C2185B;"
        )

        progress_layout.addWidget(progress_title)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setFixedHeight(30)

        progress_layout.addWidget(self.bar)

        self.progress_text = QLabel("0 dari 0 langkah selesai")
        progress_layout.addWidget(self.progress_text)

        statistik.addWidget(progress_card, 2)

        # Kartu streak
        streak_card = card()
        streak_layout = QVBoxLayout(streak_card)

        streak_layout.addWidget(QLabel("🔥 Streak"))

        self.streak = QLabel("0 hari")
        self.streak.setStyleSheet(
            "font-size:28px;font-weight:800;color:#E8559A;"
        )

        streak_layout.addWidget(self.streak)
        streak_layout.addWidget(
            QLabel("Pertahankan konsistensimu! 💗")
        )

        statistik.addWidget(streak_card, 1)

        # Target mingguan
        target_card = card()
        target_layout = QVBoxLayout(target_card)

        target_layout.addWidget(QLabel("🎯 Target Mingguan"))

        self.target = QLabel("0 / 7 hari")
        self.target.setStyleSheet(
            "font-size:28px;font-weight:800;color:#E8559A;"
        )

        target_layout.addWidget(self.target)

        self.target_bar = QProgressBar()
        self.target_bar.setRange(0, 7)

        target_layout.addWidget(self.target_bar)

        statistik.addWidget(target_card, 1)

        root.addLayout(statistik)

        # ================= KONTEN UTAMA =================

        body = QHBoxLayout()
        body.setSpacing(15)

        # Checklist pagi dan malam
        self.cols = QHBoxLayout()
        self.cols.setSpacing(15)

        body.addLayout(self.cols, 3)

        # Panel kanan
        right = QVBoxLayout()

        # ================= KALENDER =================

        kalender_card = card()
        kalender_layout = QVBoxLayout(kalender_card)

        kalender_judul = QLabel("📅 Kalender Rutinitas")
        kalender_judul.setStyleSheet(
            "font-size:17px;font-weight:800;color:#C2185B;"
        )

        kalender_layout.addWidget(kalender_judul)

        self.kalender = QCalendarWidget()
        self.kalender.setGridVisible(False)

        self.kalender.setStyleSheet("""
            QCalendarWidget QWidget {
                background: white;
                color: #4A2040;
            }

            QCalendarWidget QToolButton {
                background: #FFE3EF;
                color: #C2185B;
                border-radius: 8px;
                padding: 5px;
            }
        """)

        kalender_layout.addWidget(self.kalender)

        right.addWidget(kalender_card)

        # ================= PENGINGAT =================

        reminder_card = card()
        reminder_layout = QVBoxLayout(reminder_card)

        reminder_title = QLabel("🔔 Pengingat Rutinitas")
        reminder_title.setStyleSheet(
            "font-size:17px;font-weight:800;color:#C2185B;"
        )

        reminder_layout.addWidget(reminder_title)

        self.reminder_aktif = QCheckBox("Aktifkan pengingat")

        self.reminder_aktif.setChecked(
            self.settings.value(
                f"pengingat/{user.id}",
                False,
                type=bool
            )
        )

        reminder_layout.addWidget(self.reminder_aktif)

        reminder_layout.addWidget(QLabel("☀️ Pengingat Pagi"))

        self.jam_pagi = QTimeEdit()
        self.jam_pagi.setDisplayFormat("HH:mm")
        self.jam_pagi.setTime(QTime(7, 0))

        reminder_layout.addWidget(self.jam_pagi)

        reminder_layout.addWidget(QLabel("🌙 Pengingat Malam"))

        self.jam_malam = QTimeEdit()
        self.jam_malam.setDisplayFormat("HH:mm")
        self.jam_malam.setTime(QTime(20, 0))

        reminder_layout.addWidget(self.jam_malam)

        # Memuat jam yang pernah diatur
        for widget, nama in (
            (self.jam_pagi, "pagi"),
            (self.jam_malam, "malam")
        ):
            nilai = self.settings.value(
                f"jam/{user.id}/{nama}", ""
            )

            waktu = QTime.fromString(str(nilai), "HH:mm")

            if waktu.isValid():
                widget.setTime(waktu)

        simpan = QPushButton("💗 Simpan Pengingat")
        simpan.clicked.connect(self.simpan_pengingat)

        reminder_layout.addWidget(simpan)

        right.addWidget(reminder_card)

        body.addLayout(right, 2)

        root.addLayout(body)

        # ================= TIPS =================

        tips_card = card()
        tips_layout = QVBoxLayout(tips_card)

        tips_judul = QLabel("💡 Tips Rutinitas Hari Ini")
        tips_judul.setStyleSheet(
            "font-size:17px;font-weight:800;color:#C2185B;"
        )

        tips_layout.addWidget(tips_judul)

        tips = QLabel(
            "Lakukan skincare secara konsisten dan "
            "sesuaikan produk dengan kebutuhan kulitmu. 💗"
        )

        tips.setWordWrap(True)
        tips_layout.addWidget(tips)

        root.addWidget(tips_card)

        # ================= MENU BAWAH =================

        menu = QHBoxLayout()

        tombol_panduan = QPushButton("📖 Panduan Rutinitas")
        tombol_panduan.setObjectName("ghost")
        tombol_panduan.clicked.connect(self.panduan)

        tombol_pengingat = QPushButton("🔔 Atur Pengingat")
        tombol_pengingat.setObjectName("ghost")
        tombol_pengingat.clicked.connect(
            lambda: self.jam_pagi.setFocus()
        )

        menu.addWidget(tombol_panduan)
        menu.addWidget(tombol_pengingat)

        root.addLayout(menu)

        scroll.setWidget(container)
        self.root.addWidget(scroll)

        # Pengingat berjalan selama aplikasi terbuka
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.cek_pengingat)
        self.timer.start(30000)

        self.notifikasi_terakhir = set()

    # ================= REFRESH =================

    def refresh(self):

        while self.cols.count():

            item = self.cols.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.checks = []

        selesai = Checkin.hari_ini(self.user.id)

        for waktu, icon in (
            ("Pagi", "☀️"),
            ("Malam", "🌙")
        ):

            c = card()
            v = QVBoxLayout(c)
            v.setSpacing(12)

            langkah = [
                r for r in Rutinitas.rows()
                if r["waktu"] == waktu
            ]

            judul = QLabel(
                f"{icon} Rutinitas {waktu}"
            )

            judul.setStyleSheet(
                "font-size:19px;"
                "font-weight:800;"
                "color:#C2185B;"
            )

            v.addWidget(judul)

            counter = QLabel()
            counter.setStyleSheet(
                "color:#E8559A;font-weight:700;"
            )

            v.addWidget(counter)

            for r in langkah:

                row = QHBoxLayout()

                cb = QCheckBox(r["nama"])
                cb.setChecked(r["id"] in selesai)

                cb.setStyleSheet("""
                    QCheckBox {
                        padding:10px;
                        font-size:14px;
                        background:#FFF7FB;
                        border-radius:12px;
                    }
                """)

                cb.toggled.connect(
                    lambda on, rid=r["id"]:
                    self.toggle(rid, on)
                )

                row.addWidget(cb, 1)

                info = QPushButton("ⓘ")
                info.setObjectName("ghost")
                info.setFixedWidth(42)

                nama = r["nama"]

                info.clicked.connect(
                    lambda _, n=nama:
                    self.info_langkah(n)
                )

                row.addWidget(info)

                v.addLayout(row)

                self.checks.append(cb)

            # Jumlah langkah per kelompok
            selesai_waktu = sum(
                cb.isChecked()
                for cb in self.checks[-len(langkah):]
            ) if langkah else 0

            counter.setText(
                f"{selesai_waktu} / {len(langkah)} selesai"
            )

            v.addStretch()

            self.cols.addWidget(c)

        self.update_progress()
        self.update_kalender()
        fade_in(self)

    # ================= CHECKLIST =================

    def toggle(self, rid, on):

        Checkin.toggle(self.user.id, rid, on)

        self.refresh()

    # ================= UPDATE PROGRESS =================

    def update_progress(self):

        total = len(self.checks)

        jumlah = sum(
            cb.isChecked()
            for cb in self.checks
        )

        persen = int(
            jumlah / total * 100
        ) if total else 0

        self.bar.setValue(persen)

        self.bar.setFormat(
            f"{persen}% selesai"
        )

        self.progress_text.setText(
            f"{jumlah} dari {total} langkah selesai"
        )

        self.streak.setText(
            f"{Checkin.streak(self.user.id)} hari"
        )

        # Simpan status harian untuk kalender
        hari_ini = date.today().isoformat()

        riwayat = self.ambil_riwayat()

        if total > 0 and jumlah == total:
            riwayat.add(hari_ini)
        else:
            riwayat.discard(hari_ini)

        self.settings.setValue(
            self.riwayat_key,
            sorted(riwayat)
        )

        self.update_target(riwayat)

    # ================= RIWAYAT LOKAL =================

    def ambil_riwayat(self):

        nilai = self.settings.value(
            self.riwayat_key, []
        )

        if isinstance(nilai, str):
            nilai = [nilai] if nilai else []

        return set(nilai or [])

    # ================= TARGET MINGGUAN =================

    def update_target(self, riwayat):

        sekarang = date.today()

        awal = sekarang - timedelta(
            days=sekarang.weekday()
        )

        jumlah = sum(
            1 for i in range(7)
            if (awal + timedelta(days=i)).isoformat()
            in riwayat
        )

        self.target.setText(
            f"{jumlah} / 7 hari"
        )

        self.target_bar.setValue(jumlah)

    # ================= KALENDER =================

    def update_kalender(self):

        riwayat = self.ambil_riwayat()

        format_selesai = QTextCharFormat()
        format_selesai.setBackground(
            QColor("#FF7EB6")
        )
        format_selesai.setForeground(
            QColor("#FFFFFF")
        )

        from PySide6.QtCore import QDate

        for tanggal in riwayat:

            d = QDate.fromString(
                tanggal, "yyyy-MM-dd"
            )

            if d.isValid():
                self.kalender.setDateTextFormat(
                    d, format_selesai
                )

        self.update_target(riwayat)

    # ================= SIMPAN PENGINGAT =================

    def simpan_pengingat(self):

        self.settings.setValue(
            f"pengingat/{self.user.id}",
            self.reminder_aktif.isChecked()
        )

        self.settings.setValue(
            f"jam/{self.user.id}/pagi",
            self.jam_pagi.time().toString("HH:mm")
        )

        self.settings.setValue(
            f"jam/{self.user.id}/malam",
            self.jam_malam.time().toString("HH:mm")
        )

        QMessageBox.information(
            self,
            "Pengingat",
            "Pengaturan pengingat berhasil disimpan 💗"
        )

    # ================= CEK PENGINGAT =================

    def cek_pengingat(self):

        if not self.reminder_aktif.isChecked():
            return

        sekarang = datetime.now()

        tanggal = sekarang.date().isoformat()
        jam = sekarang.strftime("%H:%M")

        for waktu, widget in (
            ("Pagi", self.jam_pagi),
            ("Malam", self.jam_malam)
        ):

            target = widget.time().toString("HH:mm")
            key = (tanggal, waktu)

            if jam == target and key not in self.notifikasi_terakhir:

                self.notifikasi_terakhir.add(key)

                QMessageBox.information(
                    self,
                    "Pengingat SkinCek 🌸",
                    f"Saatnya melakukan rutinitas {waktu.lower()}! 💗"
                )

    # ================= INFORMASI LANGKAH =================

    def info_langkah(self, nama):

        QMessageBox.information(
            self,
            "Informasi Rutinitas 🌸",
            f"{nama}\n\n"
            "Lakukan langkah ini sesuai petunjuk "
            "produk dan kebutuhan kulitmu."
        )

    # ================= PANDUAN =================

    def panduan(self):

        QMessageBox.information(
            self,
            "Panduan Rutinitas 🌸",
            "☀️ PAGI\n"
            "1. Bersihkan wajah.\n"
            "2. Gunakan produk perawatan yang sesuai.\n"
            "3. Gunakan pelembap.\n"
            "4. Gunakan sunscreen.\n\n"
            "🌙 MALAM\n"
            "1. Bersihkan wajah.\n"
            "2. Gunakan produk perawatan yang sesuai.\n"
            "3. Gunakan pelembap malam.\n\n"
            "Sesuaikan urutan dengan petunjuk produk."
        )

# ---------------- Cek Kulit (transaksi baru) ----------------
QUESTIONS = [
    ("1. Satu jam setelah cuci muka, kulitmu terasa…",
     [("Ketarik & kering", "Kering"), ("Nyaman, tidak berminyak", "Normal"),
      ("Berminyak di dahi & hidung", "Kombinasi"), ("Berminyak di seluruh wajah", "Berminyak")]),
    ("2. Bagaimana ukuran pori-pori wajahmu?",
     [("Nyaris tidak terlihat", "Kering"), ("Kecil & halus", "Normal"),
      ("Besar di area hidung", "Kombinasi"), ("Besar di banyak area", "Berminyak")]),
    ("3. Menjelang sore, wajahmu…",
     [("Kusam / bersisik", "Kering"), ("Tetap segar", "Normal"),
      ("Mengkilap di T-zone", "Kombinasi"), ("Mengkilap di seluruh wajah", "Berminyak")]),
    ("4. Seberapa mudah kulitmu perih atau kemerahan?",
     [("Sangat mudah", "Sensitif"), ("Kadang-kadang", None), ("Hampir tidak pernah", None)]),
]


class ResultDialog(QDialog):
    def __init__(self, parent, analisis, jenis):
        super().__init__(parent)
        self.setWindowTitle("Hasil Cek Kulit")
        self.setStyleSheet(QSS + "QDialog{background:#FFF0F6;}")
        self.setMinimumWidth(720)
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(Mascot(120, "wow"))
        ring = ScoreRing(150)
        top.addWidget(ring)
        info = QVBoxLayout()
        t = QLabel(f"Kulitmu: {jenis}")
        t.setObjectName("title")
        tr = QHBoxLayout()
        tr.addWidget(t)
        self.lottie = LottieWidget("assets/heart.json", 56)
        tr.addWidget(self.lottie)
        tr.addStretch()
        info.addLayout(tr)
        ml = QLabel("Masalah: " + (", ".join(analisis.masalah_list()) or "tidak ada 🎉"))
        ml.setWordWrap(True)
        ml.setMinimumWidth(260)
        info.addWidget(ml)
        info.addWidget(QLabel("Skor kesehatan kulit (0–100)"))
        top.addLayout(info)
        lay.addLayout(top)
        lay.addWidget(QLabel("<b>Rekomendasi produk untukmu:</b>"))
        for r in analisis.rekomendasi_list():
            lay.addWidget(QLabel(f"• {r['nama']} ({r['kategori']}) — Rp {r['harga']:,}".replace(",", ".")))
        row = QHBoxLayout()
        self.analisis, self.jenis = analisis, jenis
        bs = QPushButton("🔊 Bacakan")
        bs.setObjectName("ghost")
        bs.clicked.connect(self.bacakan)
        bp = QPushButton("📄 Ekspor PDF")
        bp.setObjectName("ghost")
        bp.clicked.connect(lambda: self.pdf())
        ok = QPushButton("Lihat Riwayat 💖")
        ok.clicked.connect(self.accept)
        for b in (bs, bp, ok):
            row.addWidget(b)
        lay.addLayout(row)
        self.speaker = Speaker()
        self.speaker.ready.connect(self._play)
        self.speaker.failed.connect(lambda e: msg_error(self, "Suara butuh internet & library gTTS.\n" + e))
        ring.set_score(analisis.skor)


def _bacakan(self):
    produk = ", ".join(r["nama"] for r in self.analisis.rekomendasi_list())
    self.speaker.speak(f"Kulit kamu termasuk jenis {self.jenis}. Skor kesehatan kulit kamu {self.analisis.skor} dari 100. "
                       f"Produk yang cocok untukmu: {produk}.")


def _play(self, path):
    try:
        from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
        self.audio = QAudioOutput()
        self.player = QMediaPlayer()
        self.player.setAudioOutput(self.audio)
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()
    except Exception as e:
        msg_error(self, "Audio tidak bisa diputar: " + str(e))


def _pdf(self, path=None):
    p = export_pdf(self, self.analisis, self.jenis, path)
    if p and path is None:
        QMessageBox.information(self, "Tersimpan", f"PDF disimpan di:\n{p}")
    return p


ResultDialog.bacakan, ResultDialog._play, ResultDialog.pdf = _bacakan, _play, _pdf


class CekKulitPage(BasePage):
    done = Signal()

    def __init__(self, user):
        super().__init__(
            "Cek Kulit 🌸",
            "Kenali kondisi kulitmu melalui pemeriksaan sederhana."
        )

        self.user = user
        self.settings = QSettings("SkinCek", "SkinCek")

        self.groups = []
        self.checks = []
        self.foto_path = None
        self.step = 0

        self.setStyleSheet("""
            QFrame#stepCard {
                background: white;
                border: 1px solid #FFD6E7;
                border-radius: 22px;
            }

            QFrame#answerCard {
                background: #FFF7FB;
                border: 2px solid #FFD6E7;
                border-radius: 17px;
            }

            QLabel#sectionTitle {
                font-size: 19px;
                font-weight: 800;
                color: #C2185B;
            }

            QPushButton#softButton {
                background: #FFE3EF;
                color: #C2185B;
                border-radius: 14px;
                padding: 11px;
            }

            QPushButton#softButton:hover {
                background: #FFD0E4;
            }
        """)

        # =========================
        # AREA UTAMA
        # =========================

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        container = QWidget()
        container.setStyleSheet("background:#FFF0F6;")

        root = QVBoxLayout(container)
        root.setSpacing(16)

        # =========================
        # HEADER PROGRESS
        # =========================

        progress_card = card()
        progress_layout = QVBoxLayout(progress_card)

        self.step_label = QLabel("Langkah 1 dari 7")
        self.step_label.setStyleSheet(
            "font-size:15px;"
            "font-weight:800;"
            "color:#C2185B;"
        )

        progress_layout.addWidget(self.step_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 7)
        self.progress.setValue(1)
        self.progress.setTextVisible(True)
        self.progress.setFormat("%p%")

        progress_layout.addWidget(self.progress)

        root.addWidget(progress_card)

        # =========================
        # KOLOM KONTEN DAN TIPS
        # =========================

        body = QHBoxLayout()
        body.setSpacing(15)

        left = QVBoxLayout()

        self.stack = QStackedWidget()

        # =========================
        # 4 HALAMAN PERTANYAAN
        # =========================

        for nomor, (pertanyaan, pilihan) in enumerate(QUESTIONS):

            halaman = QWidget()
            layout = QVBoxLayout(halaman)

            kotak = card()
            isi = QVBoxLayout(kotak)
            isi.setSpacing(15)

            badge = QLabel(f"🌸 Pertanyaan {nomor + 1} dari 4")
            badge.setStyleSheet(
                "color:#E8559A;"
                "font-weight:800;"
                "font-size:14px;"
            )
            isi.addWidget(badge)

            judul = QLabel(pertanyaan)
            judul.setObjectName("sectionTitle")
            judul.setWordWrap(True)

            isi.addWidget(judul)

            group = QButtonGroup(self)

            pilihan_layout = QGridLayout()
            pilihan_layout.setSpacing(12)

            ikon = ["🌷", "✨", "💧", "🩷"]

            for i, (teks, nilai) in enumerate(pilihan):

                pilihan_card = QFrame()
                pilihan_card.setObjectName("answerCard")

                pilihan_isi = QVBoxLayout(pilihan_card)

                simbol = QLabel(ikon[i % len(ikon)])
                simbol.setAlignment(Qt.AlignCenter)
                simbol.setStyleSheet("font-size:28px;")

                pilihan_isi.addWidget(simbol)

                radio = QRadioButton(teks)
                radio.setStyleSheet(
                    "font-size:14px;"
                    "font-weight:600;"
                    "color:#4A2040;"
                    "padding:8px;"
                )

                radio.setMinimumHeight(45)

                group.addButton(radio, i)
                pilihan_isi.addWidget(radio)

                # Warna berubah ketika dipilih
                radio.toggled.connect(
                    lambda checked, c=pilihan_card:
                    self.warna_pilihan(c, checked)
                )

                pilihan_layout.addWidget(
                    pilihan_card,
                    i // 2,
                    i % 2
                )

            isi.addLayout(pilihan_layout)

            layout.addWidget(kotak)
            layout.addStretch()

            self.groups.append((group, pilihan))
            self.stack.addWidget(halaman)

        # =========================
        # HALAMAN MASALAH KULIT
        # =========================

        masalah_page = QWidget()
        masalah_layout = QVBoxLayout(masalah_page)

        masalah_card = card()
        mv = QVBoxLayout(masalah_card)
        mv.setSpacing(14)

        masalah_judul = QLabel("🌸 Masalah Kulit")
        masalah_judul.setObjectName("sectionTitle")
        mv.addWidget(masalah_judul)

        penjelasan = QLabel(
            "Pilih masalah kulit yang sedang kamu alami. "
            "Kamu boleh memilih lebih dari satu."
        )
        penjelasan.setWordWrap(True)
        mv.addWidget(penjelasan)

        self.mgrid = QGridLayout()
        self.mgrid.setSpacing(12)
        mv.addLayout(self.mgrid)

        self.catatan = QLineEdit()
        self.catatan.setPlaceholderText(
            "Catatan tambahan (opsional)..."
        )

        mv.addWidget(self.catatan)

        self.mic = QPushButton(
            "🎤 Isi masalah kulit dengan suara"
        )
        self.mic.setObjectName("softButton")

        self.mic.clicked.connect(self.dengar)
        mv.addWidget(self.mic)

        # Mempertahankan fitur suara lama
        self.voice = VoiceInput()

        self.voice.heard.connect(self._terdengar)
        self.voice.failed.connect(self._gagal_suara)

        masalah_layout.addWidget(masalah_card)
        masalah_layout.addStretch()

        self.stack.addWidget(masalah_page)

        # =========================
        # HALAMAN UNGGAH FOTO
        # =========================

        foto_page = QWidget()
        foto_layout = QVBoxLayout(foto_page)

        foto_card = card()
        fv = QVBoxLayout(foto_card)
        fv.setSpacing(15)

        foto_judul = QLabel("📸 Unggah Foto Wajah")
        foto_judul.setObjectName("sectionTitle")

        fv.addWidget(foto_judul)

        foto_keterangan = QLabel(
            "Tambahkan foto wajah jika ingin "
            "melengkapi dokumentasi pemeriksaan. "
            "Langkah ini boleh dilewati."
        )
        foto_keterangan.setWordWrap(True)

        fv.addWidget(foto_keterangan)

        self.preview_foto = QLabel(
            "📷\nBelum ada foto dipilih"
        )

        self.preview_foto.setAlignment(Qt.AlignCenter)
        self.preview_foto.setMinimumHeight(230)

        self.preview_foto.setStyleSheet("""
            background:#FFF7FB;
            border:2px dashed #FFB5D3;
            border-radius:18px;
            color:#C2185B;
            font-size:17px;
        """)

        fv.addWidget(self.preview_foto)

        pilih_foto = QPushButton("📁 Pilih Foto")
        pilih_foto.clicked.connect(self.pilih_foto)

        fv.addWidget(pilih_foto)

        hapus_foto = QPushButton("Hapus Foto")
        hapus_foto.setObjectName("softButton")
        hapus_foto.clicked.connect(self.hapus_foto)

        fv.addWidget(hapus_foto)

        info_foto = QLabel(
            "🔒 Foto hanya ditampilkan sebagai pratinjau "
            "dalam sesi pemeriksaan ini. "
            "Foto tidak digunakan untuk menghitung skor kulit."
        )

        info_foto.setWordWrap(True)
        info_foto.setStyleSheet(
            "color:#B08AA0;font-size:12px;"
        )

        fv.addWidget(info_foto)

        foto_layout.addWidget(foto_card)
        foto_layout.addStretch()

        self.stack.addWidget(foto_page)

        # =========================
        # HALAMAN RINGKASAN
        # =========================

        hasil_page = QWidget()
        hasil_layout = QVBoxLayout(hasil_page)

        hasil_card = card()
        hv = QVBoxLayout(hasil_card)
        hv.setSpacing(15)

        hasil_judul = QLabel("✨ Ringkasan Pemeriksaan")
        hasil_judul.setObjectName("sectionTitle")

        hv.addWidget(hasil_judul)

        self.ringkasan = QLabel()
        self.ringkasan.setWordWrap(True)

        self.ringkasan.setStyleSheet("""
            background:#FFF7FB;
            padding:18px;
            border-radius:16px;
            font-size:14px;
        """)

        hv.addWidget(self.ringkasan)

        self.analisis_btn = QPushButton(
            "✨ Analisis Sekarang"
        )

        self.analisis_btn.setStyleSheet(
            "font-size:16px;padding:15px;"
        )

        self.analisis_btn.clicked.connect(self.analisis)
        hv.addWidget(self.analisis_btn)

        hasil_layout.addWidget(hasil_card)
        hasil_layout.addStretch()

        self.stack.addWidget(hasil_page)

        left.addWidget(self.stack)

        # =========================
        # TOMBOL NAVIGASI
        # =========================

        navigasi = QHBoxLayout()

        self.kembali_btn = QPushButton(
            "← Sebelumnya"
        )

        self.kembali_btn.setObjectName("softButton")
        self.kembali_btn.clicked.connect(self.sebelumnya)

        self.lanjut_btn = QPushButton(
            "Selanjutnya →"
        )
        self.lanjut_btn.setStyleSheet("""
    QPushButton {
        background-color: #F43F91;
        color: white;
        border: none;
        border-radius: 14px;
        padding: 14px 30px;
        font-size: 15px;
        font-weight: bold;
    }

    QPushButton:hover {
        background-color: #D92D7A;
    }

    QPushButton:disabled {
        background-color: #F8BBD5;
        color: #8B456A;
    }
""")

        self.lanjut_btn.clicked.connect(self.selanjutnya)

        navigasi.addWidget(self.kembali_btn)
        navigasi.addStretch()
        navigasi.addWidget(self.lanjut_btn)

        left.addLayout(navigasi)

        body.addLayout(left, 3)

        # =========================
        # PANEL FITUR TAMBAHAN
        # =========================

        right = QVBoxLayout()

        fitur_card = card()
        fitur_layout = QVBoxLayout(fitur_card)

        fitur_judul = QLabel("💗 Fitur Tambahan")
        fitur_judul.setObjectName("sectionTitle")

        fitur_layout.addWidget(fitur_judul)

        tombol_foto = QPushButton("📸 Unggah Foto")
        tombol_foto.setObjectName("softButton")
        tombol_foto.clicked.connect(
            lambda: self.ke_langkah(5)
        )

        fitur_layout.addWidget(tombol_foto)

        tombol_suara = QPushButton("🎤 Isi dengan Suara")
        tombol_suara.setObjectName("softButton")
        tombol_suara.clicked.connect(
            lambda: self.ke_langkah(4)
        )

        fitur_layout.addWidget(tombol_suara)

        tombol_terakhir = QPushButton(
            "🕒 Gunakan Jawaban Terakhir"
        )

        tombol_terakhir.setObjectName("softButton")
        tombol_terakhir.clicked.connect(
            self.gunakan_hasil_terakhir
        )

        fitur_layout.addWidget(tombol_terakhir)

        right.addWidget(fitur_card)

        # =========================
        # TIPS CEK KULIT
        # =========================

        tips_card = card()
        tips_layout = QVBoxLayout(tips_card)

        tips = QLabel("💡 Tips Saat Cek Kulit")
        tips.setObjectName("sectionTitle")

        tips_layout.addWidget(tips)

        tips_text = QLabel(
            "✅ Jawab sesuai kondisi kulitmu.\n\n"
            "✅ Pilih masalah kulit yang dialami.\n\n"
            "✅ Gunakan pencahayaan yang baik "
            "jika menambahkan foto.\n\n"
            "✅ Periksa kembali jawaban "
            "sebelum analisis."
        )

        tips_text.setWordWrap(True)
        tips_layout.addWidget(tips_text)

        right.addWidget(tips_card)
        right.addStretch()

        body.addLayout(right, 1)

        root.addLayout(body)

        self.scroll.setWidget(container)
        self.root.addWidget(self.scroll)

        self.ke_langkah(0)

    # =========================
    # WARNA PILIHAN JAWABAN
    # =========================

    def warna_pilihan(self, frame, checked):

        if checked:
            frame.setStyleSheet("""
                QFrame#answerCard {
                    background:#FFE3EF;
                    border:2px solid #F43F91;
                    border-radius:17px;
                }
            """)
        else:
            frame.setStyleSheet("")

    # =========================
    # NAVIGASI PERTANYAAN
    # =========================

    def ke_langkah(self, nomor):

        self.step = max(
            0,
            min(nomor, self.stack.count() - 1)
        )

        self.stack.setCurrentIndex(self.step)

        total = self.stack.count()

        self.step_label.setText(
            f"Langkah {self.step + 1} dari {total}"
        )

        self.progress.setRange(0, total)
        self.progress.setValue(self.step + 1)

        self.kembali_btn.setEnabled(
            self.step > 0
        )

        self.lanjut_btn.setVisible(
            self.step < total - 1
        )

        if self.step == total - 1:
            self.update_ringkasan()

        self.scroll.verticalScrollBar().setValue(0)

    def sebelumnya(self):

        if self.step > 0:
            self.ke_langkah(self.step - 1)

    def selanjutnya(self):

        # Validasi saat meninggalkan pertanyaan
        if self.step < len(self.groups):

            group, _ = self.groups[self.step]

            if group.checkedId() < 0:

                msg_error(
                    self,
                    "Pilih salah satu jawaban dahulu ya 🌸"
                )
                return

        self.ke_langkah(self.step + 1)

    # =========================
    # REFRESH HALAMAN
    # =========================

    def refresh(self):

        for group, _ in self.groups:

            group.setExclusive(False)

            for tombol in group.buttons():
                tombol.setChecked(False)

            group.setExclusive(True)

        # Hapus checkbox lama dari layout
        while self.mgrid.count():

            item = self.mgrid.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.checks = []

        for i, masalah in enumerate(Masalah.rows()):

            cb = QCheckBox(masalah["nama"])

            cb.setStyleSheet(
                "font-size:14px;"
                "padding:10px;"
            )

            self.mgrid.addWidget(
                cb,
                i // 2,
                i % 2
            )

            self.checks.append(
                (cb, masalah["id"])
            )

        self.catatan.clear()
        self.hapus_foto()
        self.ke_langkah(0)

        fade_in(self)

    # =========================
    # TAMPILKAN FOTO
    # =========================

    def pilih_foto(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Pilih Foto Wajah",
            "",
            "Gambar (*.png *.jpg *.jpeg *.webp)"
        )

        if not path:
            return

        pixmap = QPixmap(path)

        if pixmap.isNull():

            msg_error(
                self,
                "Foto tidak dapat dibuka."
            )
            return

        self.foto_path = path

        gambar = pixmap.scaled(
            300,
            220,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.preview_foto.setPixmap(gambar)

    def hapus_foto(self):

        self.foto_path = None

        self.preview_foto.clear()

        self.preview_foto.setText(
            "📷\nBelum ada foto dipilih"
        )

    # =========================
    # REKAM SUARA
    # =========================

    def dengar(self):

        self.mic.setText(
            "🎤 Mendengarkan..."
        )

        self.mic.setEnabled(False)

        self.voice.listen()

    def _reset_mic(self):

        self.mic.setText(
            "🎤 Isi masalah kulit dengan suara"
        )

        self.mic.setEnabled(True)

    def _terdengar(self, teks):

        self._reset_mic()

        ids = cocokkan_masalah(
            teks,
            Masalah.rows()
        )

        for cb, mid in self.checks:

            if mid in ids:
                cb.setChecked(True)

        self.catatan.setText(teks)

        QMessageBox.information(
            self,
            "Suara Terdeteksi",
            f"Ucapan: {teks}\n\n"
            f"{len(ids)} masalah kulit dipilih."
        )

    def _gagal_suara(self, err):

        self._reset_mic()

        msg_error(
            self,
            "Suara tidak bisa diproses.\n"
            "Periksa mikrofon dan koneksi internet.\n"
            + str(err)
        )

    # =========================
    # SIMPAN JAWABAN TERAKHIR
    # =========================

    def simpan_jawaban(self):

        nomor_jawaban = [
            group.checkedId()
            for group, _ in self.groups
        ]

        masalah_terpilih = [
            mid
            for cb, mid in self.checks
            if cb.isChecked()
        ]

        data = {
            "jawaban": nomor_jawaban,
            "masalah": masalah_terpilih,
            "catatan": self.catatan.text()
        }

        key = f"cek_kulit/{self.user.id}"

        self.settings.setValue(
            key,
            json.dumps(data)
        )

    # =========================
    # GUNAKAN JAWABAN TERAKHIR
    # =========================

    def gunakan_hasil_terakhir(self):

        key = f"cek_kulit/{self.user.id}"

        data_json = self.settings.value(
            key,
            ""
        )

        if not data_json:

            QMessageBox.information(
                self,
                "Belum Ada Data",
                "Belum ada jawaban pemeriksaan "
                "yang tersimpan di perangkat ini."
            )
            return

        try:
            data = json.loads(data_json)

        except (ValueError, TypeError):

            msg_error(
                self,
                "Data jawaban sebelumnya tidak valid."
            )
            return

        jawaban = data.get("jawaban", [])

        for i, nomor in enumerate(jawaban):

            if i >= len(self.groups):
                break

            group, _ = self.groups[i]

            if isinstance(nomor, int):

                tombol = group.button(nomor)

                if tombol:
                    tombol.setChecked(True)

        masalah = data.get("masalah", [])

        for cb, mid in self.checks:

            cb.setChecked(mid in masalah)

        self.catatan.setText(
            str(data.get("catatan", ""))
        )

        QMessageBox.information(
            self,
            "Berhasil 💗",
            "Jawaban terakhir berhasil dimuat.\n"
            "Silakan periksa kembali kondisi kulitmu."
        )

        self.ke_langkah(0)

    # =========================
    # RINGKASAN PEMERIKSAAN
    # =========================

    def update_ringkasan(self):

        teks = "<b>Jawaban Pemeriksaan:</b><br><br>"

        for i, (group, pilihan) in enumerate(self.groups):

            nomor = group.checkedId()

            if 0 <= nomor < len(pilihan):
                jawaban = pilihan[nomor][0]
            else:
                jawaban = "Belum dijawab"

            teks += (
                f"<b>Pertanyaan {i + 1}:</b> "
                f"{jawaban}<br><br>"
            )

        masalah = [
            cb.text()
            for cb, _ in self.checks
            if cb.isChecked()
        ]

        teks += "<b>Masalah Kulit:</b><br>"

        teks += (
            ", ".join(masalah)
            if masalah
            else "Tidak ada yang dipilih"
        )

        teks += "<br><br><b>Foto:</b> "

        teks += (
            "Sudah dipilih"
            if self.foto_path
            else "Tidak ditambahkan"
        )

        self.ringkasan.setText(teks)

    # =========================
    # ANALISIS KULIT
    # =========================

    def analisis(self):

        jawaban = []

        for group, pilihan in self.groups:

            nomor = group.checkedId()

            if nomor < 0:

                msg_error(
                    self,
                    "Lengkapi semua pertanyaan "
                    "sebelum analisis ya 🌸"
                )
                return

            jawaban.append(
                pilihan[nomor][1]
            )

        ids = [
            mid
            for cb, mid in self.checks
            if cb.isChecked()
        ]

        try:

            a, jenis = AnalisisService.proses(
                self.user.id,
                jawaban,
                ids,
                self.catatan.text().strip()
            )

        except Exception as e:

            msg_error(
                self,
                "Analisis gagal:\n" + str(e)
            )
            return

        # Simpan jawaban setelah analisis berhasil
        self.simpan_jawaban()

        # Tampilkan hasil dengan dialog lama
        ResultDialog(
            self,
            a,
            jenis
        ).exec()

        # Memberi tahu aplikasi bahwa analisis selesai
        self.done.emit()

 # ================= RIWAYAT PEMERIKSAAN =================
class RiwayatPage(BasePage):
  
    def __init__(self, user, go_cek):
        super().__init__(
            "Riwayat Pemeriksaan 📋",
            "Lihat dan kelola hasil pemeriksaan kulitmu."
        )

        self.user = user
        self.selected_id = None
        self.selected_row = None
        self.filtered_rows = []
        self.page_index = 0
        self.page_size = 5

        # ================= TOMBOL ATAS =================

        cek_baru = QPushButton("＋ Cek Baru")
        cek_baru.clicked.connect(go_cek)
        self.header.addWidget(cek_baru)

        pdf_btn = QPushButton("📄 Unduh PDF")
        pdf_btn.setObjectName("ghost")
        pdf_btn.clicked.connect(self.unduh_pdf)
        self.header.addWidget(pdf_btn)

        # ================= STATISTIK =================

        statistik = QHBoxLayout()
        statistik.setSpacing(12)

        self.stat_labels = {}

        data_statistik = [
            ("total", "📋 Total Pemeriksaan"),
            ("skor", "⭐ Skor Terakhir"),
            ("jenis", "🧴 Jenis Kulit Terakhir"),
            ("perubahan", "📈 Perubahan Skor")
        ]

        for key, judul in data_statistik:

            box = card()
            layout = QVBoxLayout(box)

            angka = QLabel("-")

            angka.setStyleSheet("""
                font-size:27px;
                font-weight:800;
                color:#E8559A;
            """)

            label = QLabel(judul)
            label.setWordWrap(True)

            layout.addWidget(angka)
            layout.addWidget(label)

            self.stat_labels[key] = angka

            statistik.addWidget(box)

        self.root.addLayout(statistik)

        # ================= FILTER =================

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "🔍 Cari riwayat..."
        )

        self.search.textChanged.connect(
            self.apply_filter
        )

        filter_layout.addWidget(self.search, 2)

        self.periode = QComboBox()

        self.periode.addItems([
            "Semua Periode",
            "7 Hari Terakhir",
            "30 Hari Terakhir"
        ])

        self.periode.currentIndexChanged.connect(
            self.apply_filter
        )

        filter_layout.addWidget(self.periode, 1)

        self.jenis_filter = QComboBox()
        self.jenis_filter.addItem("Semua Jenis Kulit")

        self.jenis_filter.currentIndexChanged.connect(
            self.apply_filter
        )

        filter_layout.addWidget(self.jenis_filter, 1)

        self.root.addLayout(filter_layout)

        # ================= BAGIAN UTAMA =================

        body = QHBoxLayout()
        body.setSpacing(15)

        # ================= DAFTAR RIWAYAT =================

        daftar_card = card()

        daftar_layout = QVBoxLayout(daftar_card)

        judul_daftar = QLabel("📋 Daftar Pemeriksaan")
        judul_daftar.setStyleSheet("""
            font-size:18px;
            font-weight:800;
            color:#C2185B;
        """)

        daftar_layout.addWidget(judul_daftar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.list_container = QWidget()

        self.list_layout = QVBoxLayout(
            self.list_container
        )

        self.list_layout.setSpacing(10)

        self.scroll.setWidget(self.list_container)

        daftar_layout.addWidget(self.scroll)

        # ================= PAGINATION =================

        navigasi = QHBoxLayout()

        self.prev_btn = QPushButton("← Sebelumnya")
        self.prev_btn.setObjectName("ghost")
        self.prev_btn.clicked.connect(self.prev_page)

        self.page_label = QLabel("Halaman 1")
        self.page_label.setAlignment(Qt.AlignCenter)

        self.next_btn = QPushButton("Selanjutnya →")
        self.next_btn.setObjectName("ghost")
        self.next_btn.clicked.connect(self.next_page)

        navigasi.addWidget(self.prev_btn)
        navigasi.addWidget(self.page_label)
        navigasi.addWidget(self.next_btn)

        daftar_layout.addLayout(navigasi)

        body.addWidget(daftar_card, 3)

        # ================= DETAIL PEMERIKSAAN =================

        detail_card = card()

        detail_layout = QVBoxLayout(detail_card)
        detail_layout.setSpacing(13)

        detail_judul = QLabel("💗 Detail Pemeriksaan")
        detail_judul.setStyleSheet("""
            font-size:18px;
            font-weight:800;
            color:#C2185B;
        """)

        detail_layout.addWidget(detail_judul)

        # Lingkaran skor
        self.score_ring = ScoreRing(145)

        detail_layout.addWidget(
            self.score_ring,
            alignment=Qt.AlignCenter
        )

        self.detail_tanggal = QLabel("-")
        self.detail_pengguna = QLabel("-")
        self.detail_jenis = QLabel("-")

        for widget in (
            self.detail_tanggal,
            self.detail_pengguna,
            self.detail_jenis
        ):
            widget.setWordWrap(True)
            detail_layout.addWidget(widget)

        # Catatan
        catatan_judul = QLabel("📝 Catatan")
        catatan_judul.setStyleSheet(
            "font-weight:800;color:#C2185B;"
        )

        detail_layout.addWidget(catatan_judul)

        self.detail_catatan = QLabel("-")
        self.detail_catatan.setWordWrap(True)

        self.detail_catatan.setStyleSheet("""
            background:#FFE3EF;
            padding:12px;
            border-radius:12px;
        """)

        detail_layout.addWidget(self.detail_catatan)

        # Masalah kulit
        masalah_judul = QLabel("🌸 Masalah Kulit")
        masalah_judul.setStyleSheet(
            "font-weight:800;color:#C2185B;"
        )

        detail_layout.addWidget(masalah_judul)

        self.detail_masalah = QLabel("-")
        self.detail_masalah.setWordWrap(True)
        detail_layout.addWidget(self.detail_masalah)

        # Rekomendasi produk
        produk_judul = QLabel("🎁 Rekomendasi Produk")
        produk_judul.setStyleSheet(
            "font-weight:800;color:#C2185B;"
        )

        detail_layout.addWidget(produk_judul)

        self.detail_produk = QLabel("-")
        self.detail_produk.setWordWrap(True)

        detail_layout.addWidget(self.detail_produk)

        # ================= TOMBOL DETAIL =================

        tombol_detail = QVBoxLayout()

        lihat = QPushButton("👁 Lihat Lengkap")
        lihat.clicked.connect(self.detail)

        ubah = QPushButton("✏️ Ubah Catatan")
        ubah.setObjectName("ghost")
        ubah.clicked.connect(self.edit)

        hapus = QPushButton("🗑 Hapus Pemeriksaan")
        hapus.setObjectName("danger")
        hapus.clicked.connect(self.remove)

        tombol_detail.addWidget(lihat)
        tombol_detail.addWidget(ubah)
        tombol_detail.addWidget(hapus)

        detail_layout.addLayout(tombol_detail)
        detail_layout.addStretch()

        body.addWidget(detail_card, 2)

        self.root.addLayout(body, 1)

    # ================= AMBIL DATA =================

    def refresh(self):

        rows = [
            r for r in Analisis.rows()
            if self.user.is_admin
            or r["user_id"] == self.user.id
        ]

        self.all_rows = list(rows)

        # Urutkan berdasarkan tanggal terbaru
        self.all_rows.sort(
            key=lambda r: str(r.get("tanggal", "")),
            reverse=True
        )

        self.update_stats()

        jenis_sebelumnya = self.jenis_filter.currentText()

        self.jenis_filter.blockSignals(True)
        self.jenis_filter.clear()
        self.jenis_filter.addItem("Semua Jenis Kulit")

        semua_jenis = sorted({
            str(r.get("jenis_kulit", ""))
            for r in self.all_rows
            if r.get("jenis_kulit")
        })

        self.jenis_filter.addItems(semua_jenis)

        index = self.jenis_filter.findText(
            jenis_sebelumnya
        )

        if index >= 0:
            self.jenis_filter.setCurrentIndex(index)

        self.jenis_filter.blockSignals(False)

        self.apply_filter()

    # ================= STATISTIK =================

    def update_stats(self):

        rows = self.all_rows

        self.stat_labels["total"].setText(
            str(len(rows))
        )

        if rows:

            terakhir = rows[0]

            self.stat_labels["skor"].setText(
                str(terakhir["skor"])
            )

            self.stat_labels["jenis"].setText(
                str(terakhir["jenis_kulit"])
            )

            if len(rows) >= 2:

                selisih = (
                    int(rows[0]["skor"])
                    - int(rows[1]["skor"])
                )

                teks = f"{selisih:+d}"

            else:
                teks = "-"

            self.stat_labels["perubahan"].setText(teks)

        else:

            for key in ("skor", "jenis", "perubahan"):
                self.stat_labels[key].setText("-")

    # ================= FILTER DATA =================

    def apply_filter(self, *_):

        keyword = self.search.text().lower().strip()

        periode = self.periode.currentIndex()

        jenis = self.jenis_filter.currentText()

        hasil = []

        for row in self.all_rows:

            tanggal = str(row.get("tanggal", ""))
            jenis_kulit = str(row.get("jenis_kulit", ""))
            pengguna = str(row.get("pengguna", ""))
            catatan = str(row.get("catatan") or "")

            teks = (
                tanggal + " " +
                pengguna + " " +
                jenis_kulit + " " +
                catatan
            ).lower()

            if keyword not in teks:
                continue

            if (
                jenis != "Semua Jenis Kulit"
                and jenis_kulit != jenis
            ):
                continue

            if periode > 0:

                try:

                    tanggal_data = date.fromisoformat(
                        tanggal[:10]
                    )

                except ValueError:
                    continue

                batas = 7 if periode == 1 else 30

                selisih = (
                    date.today() - tanggal_data
                ).days

                if selisih < 0 or selisih >= batas:
                    continue

            hasil.append(row)

        self.filtered_rows = hasil
        self.page_index = 0

        self.render_list()

    # ================= TAMPILKAN DAFTAR =================

    def render_list(self):

        while self.list_layout.count():

            item = self.list_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        start = self.page_index * self.page_size

        halaman = self.filtered_rows[
            start:start + self.page_size
        ]

        if not halaman:

            kosong = QLabel(
                "Belum ada riwayat pemeriksaan 🌸"
            )

            kosong.setAlignment(Qt.AlignCenter)

            self.list_layout.addWidget(kosong)

        for row in halaman:

            tanggal = str(row.get("tanggal", "-"))
            jenis = str(row.get("jenis_kulit", "-"))
            skor = str(row.get("skor", "-"))

            catatan = str(
                row.get("catatan") or "Tanpa catatan"
            )

            catatan = (
                catatan[:45] + "..."
                if len(catatan) > 45
                else catatan
            )

            tombol = QPushButton(
                f"📅 {tanggal[:16]}\n"
                f"🌸 {jenis}    ⭐ {skor}\n"
                f"📝 {catatan}"
            )

            tombol.setCursor(Qt.PointingHandCursor)

            tombol.setMinimumHeight(100)

            tombol.setStyleSheet("""
                QPushButton {
                    background:#FFF7FB;
                    color:#4A2040;
                    border:1px solid #FFD0E4;
                    border-radius:16px;
                    padding:15px;
                    text-align:left;
                    font-size:14px;
                }

                QPushButton:hover {
                    background:#FFE3EF;
                    border:2px solid #F43F91;
                }

                QPushButton:pressed {
                    background:#FFB5D3;
                }
            """)

            tombol.clicked.connect(
                lambda checked=False, r=row:
                self.pilih_riwayat(r)
            )

            self.list_layout.addWidget(tombol)

        self.list_layout.addStretch()

        total_halaman = max(
            1,
            (
                len(self.filtered_rows)
                + self.page_size - 1
            ) // self.page_size
        )

        self.page_label.setText(
            f"{self.page_index + 1} / {total_halaman}"
        )

        self.prev_btn.setEnabled(
            self.page_index > 0
        )

        self.next_btn.setEnabled(
            self.page_index < total_halaman - 1
        )

        # Pilih data pertama jika ada
        if halaman:

            self.pilih_riwayat(halaman[0])

        else:

            self.selected_id = None
            self.selected_row = None

            self.kosongkan_detail()

    # ================= PILIH RIWAYAT =================

    def pilih_riwayat(self, row):

        self.selected_row = row
        self.selected_id = row["id"]

        self.detail_tanggal.setText(
            "📅 Tanggal: " +
            str(row.get("tanggal", "-"))
        )

        self.detail_pengguna.setText(
            "👤 Pengguna: " +
            str(row.get("pengguna", "-"))
        )

        jenis = str(
            row.get("jenis_kulit", "-")
        )

        self.detail_jenis.setText(
            "🧴 Jenis Kulit: " + jenis
        )

        self.detail_catatan.setText(
            str(row.get("catatan") or "Tidak ada catatan")
        )

        try:

            skor = int(row["skor"])
            self.score_ring.set_score(skor)

        except (ValueError, TypeError):
            self.score_ring.set_score(0)

        # Ambil detail dari model asli
        try:

            analisis = Analisis.find(
                self.selected_id
            )

            masalah = analisis.masalah_list()

            self.detail_masalah.setText(
                ", ".join(masalah)
                if masalah
                else "Tidak ada masalah kulit tercatat."
            )

            rekomendasi = analisis.rekomendasi_list()

            daftar_produk = []

            for produk in rekomendasi:

                nama = produk["nama"]
                kategori = produk["kategori"]
                harga = (
                    f"Rp {int(produk['harga']):,}"
                    .replace(",", ".")
                )

                daftar_produk.append(
                    f"🧴 {nama}\n"
                    f"   {kategori} | {harga}"
                )

            self.detail_produk.setText(
                "\n\n".join(daftar_produk)
                if daftar_produk
                else "Belum ada rekomendasi produk."
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:

            self.detail_masalah.setText(
                "Detail masalah tidak tersedia."
            )

            self.detail_produk.setText(
                "Rekomendasi tidak tersedia."
            )

    # ================= DETAIL KOSONG =================

    def kosongkan_detail(self):

        self.detail_tanggal.setText("-")
        self.detail_pengguna.setText("-")
        self.detail_jenis.setText("-")
        self.detail_catatan.setText("-")
        self.detail_masalah.setText("-")
        self.detail_produk.setText("-")

        self.score_ring.set_score(0)

    # ================= PAGINATION =================

    def prev_page(self):

        if self.page_index > 0:

            self.page_index -= 1
            self.render_list()

    def next_page(self):

        total = len(self.filtered_rows)

        if (
            self.page_index + 1
        ) * self.page_size < total:

            self.page_index += 1
            self.render_list()

    # ================= AMBIL PILIHAN =================

    def _selected(self):

        if self.selected_id is None:

            QMessageBox.information(
                self,
                "Pilih Riwayat",
                "Pilih pemeriksaan terlebih dahulu."
            )

            return None

        return Analisis.find(self.selected_id)

    # ================= LIHAT DETAIL =================

    def detail(self):

        analisis = self._selected()

        if analisis:

            jenis = JenisKulit.find(
                analisis.jenis_kulit_id
            ).nama

            ResultDialog(
                self,
                analisis,
                jenis
            ).exec()

    # ================= UBAH CATATAN =================

    def edit(self):

        analisis = self._selected()

        if not analisis:
            return

        teks, ok = QInputDialog.getText(
            self,
            "Ubah Catatan",
            "Catatan:",
            text=analisis.catatan or ""
        )

        if ok:

            try:

                analisis.apply_form({
                    "catatan": teks
                })

                analisis.save()

            except ValueError as e:

                msg_error(self, str(e))
                return

            self.refresh()

    # ================= HAPUS RIWAYAT =================

    def remove(self):

        analisis = self._selected()

        if not analisis:
            return

        jawaban = QMessageBox.question(
            self,
            "Hapus Riwayat",
            "Yakin ingin menghapus pemeriksaan ini?",
            QMessageBox.Yes | QMessageBox.No
        )

        if jawaban == QMessageBox.Yes:

            try:

                analisis.delete()

            except ValueError as e:

                msg_error(self, str(e))
                return

            self.selected_id = None
            self.refresh()

    # ================= UNDUH PDF =================

    def unduh_pdf(self):

        analisis = self._selected()

        if not analisis:
            return

        jenis = JenisKulit.find(
            analisis.jenis_kulit_id
        ).nama

        try:

            path = export_pdf(
                self,
                analisis,
                jenis
            )

            if path:

                QMessageBox.information(
                    self,
                    "PDF Tersimpan",
                    f"PDF berhasil disimpan di:\n{path}"
                )

        except Exception as e:

            msg_error(
                self,
                "Gagal menyimpan PDF:\n" + str(e)
            )
