import csv, html
from PySide6.QtCore import QDate, QPointF, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPen, QTextDocument, QPageSize, QColor
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QHeaderView, QAbstractItemView
from ui import *
from models import Pelanggan, Layanan

LIST_SQL = """SELECT t.id, p.nama, t.tanggal, t.total, COALESCE(SUM(b.jumlah),0), t.status
FROM transaksi t JOIN pelanggan p ON p.id=t.pelanggan_id LEFT JOIN pembayaran b ON b.transaksi_id=t.id
WHERE p.nama LIKE ? AND DATE(t.tanggal) BETWEEN ? AND ? GROUP BY t.id,p.nama ORDER BY t.id DESC"""
HEADS = ["No", "Pelanggan", "Tanggal", "Total", "Pembayaran", "Status"]

def transactions(db, name="", start="2000-01-01", end="2999-12-31"):
    return [(i, n, d, rp(total), "Lunas" if paid >= total else "Belum lunas", s)
            for i, n, d, total, paid, s in db.query(LIST_SQL, (f"%{name}%", start, end))]

def save_pdf(parent, body, name):
    path, _ = QFileDialog.getSaveFileName(parent, "Simpan PDF", name, "PDF (*.pdf)")
    if path:
        printer = QPrinter()
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(path)
        printer.setPageSize(QPageSize(QPageSize.A5))
        doc = QTextDocument()
        doc.setHtml(body)
        doc.print_(printer)

class Customers(CrudPage):
    title = "Data Pelanggan"
    table_name = "pelanggan"
    fields = [("nama", "Nama Pelanggan", True),
              ("telepon", "No. HP", True),
              ("alamat", "Alamat", False)]

    def build(self):
        self.box.setContentsMargins(22, 18, 22, 18)
        self.box.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Data Pelanggan")
        title.setStyleSheet("font-size:24px;font-weight:bold;color:#10316B;")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(picture("otter_love.png", 80, "🦦"))

        add_btn = QPushButton("+  Tambah Pelanggan")
        add_btn.setMinimumHeight(42)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton { background:#1787D9; color:white; border:none;
                border-radius:10px; padding:0 20px;
                font-size:14px; font-weight:bold; }
            QPushButton:hover { background:#0B6FBA; }
        """)
        add_btn.clicked.connect(lambda: safely(self, self.add))
        header.addWidget(add_btn)
        self.box.addLayout(header)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Cari nama pelanggan...")
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumHeight(44)
        self.search.setStyleSheet("""
            QLineEdit { background:white; color:#10316B;
                border:1px solid #C5DFF5; border-radius:12px;
                padding:0 14px; font-size:14px; }
            QLineEdit:focus { border:2px solid #1787D9; }
        """)
        self.search.textChanged.connect(lambda: safely(self, self.refresh))
        self.box.addWidget(self.search)

        self.grid = QTableWidget()
        self.grid.setColumnCount(5)
        self.grid.setHorizontalHeaderLabels(
            ["No", "Nama Pelanggan", "No. HP", "Alamat", "Aksi"])
        self.grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.grid.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.grid.setAlternatingRowColors(True)
        self.grid.setShowGrid(False)
        self.grid.verticalHeader().setVisible(False)
        self.grid.verticalHeader().setDefaultSectionSize(52)

        kepala = self.grid.horizontalHeader()
        kepala.setSectionResizeMode(QHeaderView.Stretch)
        kepala.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        kepala.setSectionResizeMode(4, QHeaderView.Fixed)
        self.grid.setColumnWidth(4, 110)

        self.grid.setStyleSheet("""
            QTableWidget { background:white; color:#10316B;
                border:1px solid #D6E9FA; border-radius:14px;
                alternate-background-color:#F5FAFF;
                selection-background-color:#CFE8FF;
                selection-color:#10316B; font-size:14px; }
            QHeaderView::section { background:white; color:#10316B;
                padding:14px 10px; border:none;
                border-bottom:2px solid #D6E9FA;
                font-weight:bold; font-size:14px; }
        """)
        self.box.addWidget(self.grid, 1)

        self.info = QLabel()
        self.info.setStyleSheet("color:#6484A5;font-size:13px;")
        self.box.addWidget(self.info)

    def refresh(self):
        rows = self.db.query(
            "SELECT id, nama, telepon, alamat FROM pelanggan "
            "WHERE nama LIKE ? ORDER BY id DESC",
            (f"%{self.search.text()}%",))
        self.grid.setRowCount(len(rows))

        for i, (pid, nama, telepon, alamat) in enumerate(rows):
            for col, value in enumerate(
                    [str(i + 1), str(nama), str(telepon), str(alamat or "-")]):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.grid.setItem(i, col, item)

            actions = QWidget()
            lay = QHBoxLayout(actions)
            lay.setContentsMargins(6, 8, 6, 8)
            lay.setSpacing(8)

            edit_btn = QPushButton("✏️")
            delete_btn = QPushButton("🗑️")
            edit_btn.setToolTip("Edit Pelanggan")
            delete_btn.setToolTip("Hapus Pelanggan")
            for btn, warna, hover in [(edit_btn, "#1787D9", "#0B6FBA"),
                                      (delete_btn, "#FF6B8A", "#E84A6F")]:
                btn.setFixedSize(38, 36)
                btn.setCursor(Qt.PointingHandCursor)
                btn.setStyleSheet(f"""
                    QPushButton {{ background:{warna}; color:white;
                        border:none; border-radius:9px; font-size:15px; }}
                    QPushButton:hover {{ background:{hover}; }}
                """)
            edit_btn.clicked.connect(
                lambda checked=False, k=pid:
                safely(self, lambda: self.edit_customer(k)))
            delete_btn.clicked.connect(
                lambda checked=False, k=pid:
                safely(self, lambda: self.delete_customer(k)))
            lay.addWidget(edit_btn)
            lay.addWidget(delete_btn)
            self.grid.setCellWidget(i, 4, actions)

        self.info.setText(f"Total {len(rows)} pelanggan" if rows
                          else "Belum ada pelanggan yang cocok.")

    def validate(self, data):
        super().validate(data)
        if not data[1].lstrip("+").isdigit():
            raise ValueError("Nomor telepon hanya boleh angka.")

    def edit_customer(self, key):
        rows = self.db.query(
            "SELECT nama, telepon, alamat FROM pelanggan WHERE id=?", (key,))
        if not rows:
            raise ValueError("Pelanggan tidak ditemukan.")
        data = self.form(rows[0])
        if data:
            self.db.execute(
                "UPDATE pelanggan SET nama=?, telepon=?, alamat=? WHERE id=?",
                data + [key])
            self.refresh()

    def delete_customer(self, key):
        if QMessageBox.question(
                self, "Hapus Pelanggan",
                "Yakin ingin menghapus pelanggan ini?",
                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute("DELETE FROM pelanggan WHERE id=?", (key,))
            self.refresh()

class Services(CrudPage):
    title = "Data Layanan"
    table_name = "layanan"
    fields = [("nama", "Nama Layanan", True),
              ("harga", "Harga", True),
              ("satuan", "Satuan", True)]

    DEFAULT_SERVICES = [
        ("Cuci Kering", 5000, "kg"), ("Cuci Setrika Ekspres", 12000, "kg"),
        ("Cuci Setrika Kilat", 18000, "kg"), ("Bed Cover", 25000, "pcs"),
        ("Selimut", 15000, "pcs"), ("Sprei", 10000, "pcs"),
        ("Bantal/Guling", 15000, "pcs"), ("Boneka", 15000, "pcs"),
        ("Karpet", 30000, "pcs"), ("Gorden", 15000, "pcs"),
        ("Sajadah", 8000, "pcs"), ("Jaket", 15000, "pcs"),
        ("Jas", 25000, "pcs"), ("Gaun", 30000, "pcs"),
        ("Kebaya", 25000, "pcs"), ("Sepatu", 25000, "pcs"),
        ("Tas", 20000, "pcs"), ("Helm", 20000, "pcs"),
    ]

    def build(self):
        self.box.setContentsMargins(22, 18, 22, 18)
        self.box.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Data Layanan")
        title.setStyleSheet("font-size:24px;font-weight:bold;color:#10316B;")
        header.addWidget(title)
        header.addStretch()

        add_btn = QPushButton("+  Tambah Layanan")
        add_btn.setMinimumHeight(42)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton { background:#1787D9; color:white; border:none;
                border-radius:10px; padding:0 20px;
                font-size:14px; font-weight:bold; }
            QPushButton:hover { background:#0B6FBA; }
        """)
        add_btn.clicked.connect(lambda: safely(self, self.add_service))
        header.addWidget(add_btn)
        self.box.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        self.container = QWidget()
        self.grid_cards = QGridLayout(self.container)
        self.grid_cards.setSpacing(18)
        self.grid_cards.setAlignment(Qt.AlignTop)
        scroll.setWidget(self.container)
        self.box.addWidget(scroll, 1)

    def refresh(self, *_):
        rows = self.db.query(
            "SELECT id, nama, harga, satuan FROM layanan ORDER BY nama")

        while self.grid_cards.count():
            item = self.grid_cards.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not rows:
            empty = QLabel("Belum ada layanan.")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color:#6484A5;font-size:16px;padding:40px;")
            self.grid_cards.addWidget(empty, 0, 0)
            return

        for i, (key, name, price, unit) in enumerate(rows):
            self.grid_cards.addWidget(
                self.create_card(key, name, price, unit), i // 3, i % 3)

    def create_card(self, key, name, price, unit):
        card = QFrame()
        card.setObjectName("serviceCard")
        card.setMinimumHeight(240)
        card.setStyleSheet("""
            QFrame#serviceCard { background:white;
                border:1px solid #D6E9FA; border-radius:20px; }
            QFrame#serviceCard:hover { border:2px solid #69B8F1;
                background:#F7FBFF; }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 16)
        layout.setSpacing(8)

        lower = name.lower()
        gambar = {
            "kilat": "layanan_kilat.png",
            "bed": "layanan_bed_cover.png",
            "selimut": "layanan_selimut.png",
            "sprei": "layanan_sprei.png",
            "bantal": "layanan_bantal.png",
            "guling": "layanan_bantal.png",
            "boneka": "layanan_boneka.png",
            "karpet": "layanan_karpet.png",
            "gorden": "layanan_gorden.png",
            "sajadah": "layanan_sajadah.png",
            "jaket": "layanan_jaket.png",
            "jas": "layanan_jas.png",
            "gaun": "layanan_gaun.png",
            "kebaya": "layanan_kebaya.png",
            "sepatu": "layanan_sepatu.png",
            "tas": "layanan_tas.png",
            "helm": "layanan_helm.png",
            "setrika": "layanan_cuci_setrika.png",
            "cuci": "layanan_cuci_kering.png",
        }
        berkas = next((v for k, v in gambar.items() if k in lower),
                      "layanan_cuci_kering.png")
        circle = picture(berkas, 110, "🧺")
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(circle)
        row.addStretch()
        layout.addLayout(row)

        name_label = QLabel(name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setWordWrap(True)
        name_label.setStyleSheet(
            "font-size:16px;font-weight:bold;color:#10316B;border:none;")
        layout.addWidget(name_label)

        price_label = QLabel(f"{rp(price)}/{unit}")
        price_label.setAlignment(Qt.AlignCenter)
        price_label.setStyleSheet(
            "font-size:14px;color:#3F5F8F;border:none;")
        layout.addWidget(price_label)
        layout.addStretch()

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        edit_btn = QPushButton("Edit")
        delete_btn = QPushButton("Hapus")
        for btn, warna, teks, hover in [
                (edit_btn, "#BFE3FF", "#1273C9", "#9BD2FF"),
                (delete_btn, "#FFD1DC", "#D9467A", "#FFB3C6")]:
            btn.setMinimumHeight(36)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{ background:{warna}; color:{teks};
                    border:none; border-radius:18px; font-weight:bold; }}
                QPushButton:hover {{ background:{hover}; }}
            """)
        edit_btn.clicked.connect(
            lambda checked=False, k=key:
            safely(self, lambda: self.edit_service(k)))
        delete_btn.clicked.connect(
            lambda checked=False, k=key:
            safely(self, lambda: self.delete_service(k)))
        buttons.addWidget(edit_btn, 1)
        buttons.addWidget(delete_btn, 1)
        layout.addLayout(buttons)
        return card

    def service_form(self, values=None):
        values = values or ("", 5000, "kg")
        dialog = QDialog(self)
        dialog.setWindowTitle("Form Layanan")
        dialog.resize(390, 260)
        form = QFormLayout(dialog)

        name = QLineEdit(str(values[0]))
        price = QSpinBox()
        price.setRange(1, 100000000)
        price.setValue(int(values[1]))
        price.setPrefix("Rp ")
        unit = QComboBox()
        unit.addItems(["kg", "pcs"])
        unit.setCurrentText(str(values[2]))

        form.addRow("Nama Layanan", name)
        form.addRow("Harga", price)
        form.addRow("Satuan", unit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        if dialog.exec() != QDialog.Accepted:
            return None
        layanan = Layanan(name.text(), price.value(), unit.currentText())
        return Layanan.nama, layanan.harga, layanan.satuan

    def add_service(self):
        data = self.service_form()
        if data:
            self.db.execute(
                "INSERT INTO layanan(nama,harga,satuan) VALUES(?,?,?)", data)
            self.refresh()

    def edit_service(self, key):
        rows = self.db.query(
            "SELECT nama,harga,satuan FROM layanan WHERE id=?", (key,))
        if not rows:
            raise ValueError("Layanan tidak ditemukan.")
        data = self.service_form(rows[0])
        if data:
            self.db.execute(
                "UPDATE layanan SET nama=?,harga=?,satuan=? WHERE id=?",
                data + (key,))
            self.refresh()

    def delete_service(self, key):
        if QMessageBox.question(
                self, "Hapus Layanan",
                "Yakin ingin menghapus layanan ini?",
                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute("DELETE FROM layanan WHERE id=?", (key,))
            self.refresh()
from PySide6.QtCore import Qt, QDate, QPointF, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPen, QColor

class Grafik(QWidget):
    def __init__(self):
        super().__init__()
        self.data = []  # [(nama_bulan, nilai)]
        self.setMinimumHeight(220)

    def paintEvent(self, event):
        if not self.data:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        kiri, atas = 75, 12
        lebar = self.width() - kiri - 20
        tinggi = self.height() - atas - 32
        puncak = max(max(n for _, n in self.data), 1)

        for i in range(4):
            y = atas + tinggi - tinggi * i / 3
            p.setPen(QColor("#E3EEF9"))
            p.drawLine(QPointF(kiri, y), QPointF(kiri + lebar, y))
            p.setPen(QColor("#6484A5"))
            p.drawText(QRectF(0, y - 10, kiri - 8, 20),
                       Qt.AlignRight | Qt.AlignVCenter,
                       rp(int(puncak * i / 3)))

        titik = []
        for i, (bulan, nilai) in enumerate(self.data):
            x = kiri + 15 + (lebar - 30) * i / max(len(self.data) - 1, 1)
            titik.append(QPointF(x, atas + tinggi - tinggi * nilai / puncak))
            p.drawText(QRectF(x - 25, atas + tinggi + 8, 50, 20),
                       Qt.AlignCenter, bulan)

        garis = QPainterPath(titik[0])
        for a, b in zip(titik, titik[1:]):
            tengah = (a.x() + b.x()) / 2
            garis.cubicTo(tengah, a.y(), tengah, b.y(), b.x(), b.y())

        p.strokePath(garis, QPen(QColor("#1787D9"), 3))
        p.setPen(QPen(QColor("white"), 2))
        p.setBrush(QColor("#1787D9"))
        for t in titik:
            p.drawEllipse(t, 6, 6)


class Dashboard(Page):
    title = "Dashboard"

    def kotak(self, latar="white"):
        f = QFrame()
        f.setObjectName("kotak")
        f.setStyleSheet(
            f"QFrame#kotak{{background:{latar};border:1px solid #D6E9FA;"
            "border-radius:16px;}"
            "QFrame#kotak QLabel{background:transparent;border:none;"
            "color:#10316B;}"
        )
        return f

    def build(self):
        self.box.setContentsMargins(18, 8, 18, 12)
        self.box.setSpacing(14)
        judul = "font-size:17px;font-weight:bold;"

        # SAPAAN DAN BERANG-BERANG
        kepala = QHBoxLayout()
        sapaan = QVBoxLayout()
        self.hello = QLabel("Halo, Admin! 👋")
        self.hello.setStyleSheet(
            "font-size:28px;font-weight:bold;color:#10316B;"
        )
        sub = QLabel("Selamat datang di Rezky Laundry")
        sub.setStyleSheet("font-size:15px;color:#3F5F8F;")
        sapaan.addStretch()
        sapaan.addWidget(self.hello)
        sapaan.addWidget(sub)
        sapaan.addStretch()
        kepala.addLayout(sapaan, 1)
        kepala.addWidget(picture("otter_dashboard.png", 105, "🦦"))
        kepala.addSpacing(35)
        self.box.addLayout(kepala)

        # EMPAT KARTU
        baris = QHBoxLayout()
        baris.setSpacing(12)
        self.cards = []
        for ikon, nama, warna in [
            ("👥", "Total Pelanggan", "#E3F1FF"),
            ("🛒", "Total Transaksi", "#FFE8F0"),
            ("🕒", "Transaksi Proses", "#E0F8EC"),
            ("👛", "Total Pendapatan", "#EFE8FF"),
        ]:
            k = self.kotak(warna)
            h = QHBoxLayout(k)
            h.setContentsMargins(16, 14, 16, 14)
            gambar = QLabel(ikon)
            gambar.setStyleSheet("font-size:32px;")
            v = QVBoxLayout()
            nilai = QLabel("0")
            nilai.setStyleSheet("font-size:22px;font-weight:bold;")
            v.addWidget(QLabel(nama))
            v.addWidget(nilai)
            h.addWidget(gambar)
            h.addLayout(v, 1)
            baris.addWidget(k)
            self.cards.append(nilai)
        self.box.addLayout(baris)

        # GRAFIK DAN TRANSAKSI TERBARU
        bawah = QHBoxLayout()
        bawah.setSpacing(12)

        kiri = self.kotak()
        v = QVBoxLayout(kiri)
        t = QLabel("Grafik Pendapatan")
        t.setStyleSheet(judul)
        self.grafik = Grafik()
        v.addWidget(t)
        v.addWidget(self.grafik, 1)

        kanan = self.kotak()
        v = QVBoxLayout(kanan)
        atas = QHBoxLayout()
        t = QLabel("Transaksi Terbaru")
        t.setStyleSheet(judul)
        self.history_button = QPushButton("Lihat Semua ›")
        self.history_button.setStyleSheet(
            "background:transparent;border:none;"
            "color:#1787D9;font-weight:bold;"
        )
        atas.addWidget(t)
        atas.addStretch()
        atas.addWidget(self.history_button)
        v.addLayout(atas)
        self.grid = table()
        v.addWidget(self.grid, 1)

        bawah.addWidget(kiri, 3)
        bawah.addWidget(kanan, 2)
        self.box.addLayout(bawah, 1)

        # Tombol lama tetap dibuat (tidak ditampilkan) supaya
        # kode jendela utama yang memakainya tidak eror
        self.customer_button = QPushButton()
        self.transaction_button = QPushButton()
        self.status_button = QPushButton()

    def refresh(self):
        def satu(sql):
            return self.db.query(sql)[0][0] or 0

        isi = [
            satu("SELECT COUNT(*) FROM pelanggan"),
            satu("SELECT COUNT(*) FROM transaksi"),
            satu("SELECT COUNT(*) FROM transaksi "
                 "WHERE status IN ('Menunggu','Diproses')"),
            rp(satu("SELECT COALESCE(SUM(jumlah),0) FROM pembayaran")),
        ]
        for label, nilai in zip(self.cards, isi):
            label.setText(str(nilai))

        hasil = self.db.query(
                       "SELECT CAST(strftime('%Y',tanggal) AS INTEGER),"
            "CAST(strftime('%m',tanggal) AS INTEGER),SUM(jumlah) "
            "FROM pembayaran GROUP BY 1,2"
        )
        total = {(int(t), int(b)): float(j) for t, b, j in hasil}
        nama = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
                "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
        self.grafik.data = []
        for mundur in range(5, -1, -1):
            d = QDate.currentDate().addMonths(-mundur)
            self.grafik.data.append(
                (nama[d.month() - 1], total.get((d.year(), d.month()), 0))
            )
        self.grafik.update()

        fill(
            self.grid,
            ["No", "Pelanggan", "Total"],
            [(r[0], r[1], r[3]) for r in transactions(self.db)[:5]]
        )
class Cashier(Page):
    title = "Transaksi Kasir"

    def build(self):
        from PySide6.QtWidgets import QGraphicsDropShadowEffect
        from PySide6.QtGui import QColor
        self.shadow = lambda: self._shadow(QGraphicsDropShadowEffect, QColor)

        self.box.setContentsMargins(22, 16, 22, 16)
        self.box.setSpacing(14)
        columns = QHBoxLayout()
        columns.setSpacing(16)

        font = "font-family:'Segoe UI';"
        input_style = f"""
            QComboBox, QDoubleSpinBox {{ background:white; color:#10316B;
                border:1px solid #C5DFF5; border-radius:12px;
                padding:0 12px; font-size:14px; {font} }}
            QComboBox:focus, QDoubleSpinBox:focus {{
                border:2px solid #1787D9; }}
        """
        label_style = f"color:#10316B;font-size:14px;font-weight:600;{font}"

        # ===== KIRI =====
        form_frame = QFrame()
        form_frame.setObjectName("panel")
        form_frame.setGraphicsEffect(self.shadow())
        form = QVBoxLayout(form_frame)
        form.setContentsMargins(20, 18, 20, 18)
        form.setSpacing(7)

        self.customer = QComboBox()
        self.service = QComboBox()
        self.parfum = QComboBox()
        self.parfum.addItems(["Biasa (Gratis)", "Premium (+Rp2.000)"])
        for w in (self.customer, self.service, self.parfum):
            w.setMinimumHeight(44)
            w.setMinimumWidth(0)
            w.setSizeAdjustPolicy(
                QComboBox.AdjustToMinimumContentsLengthWithIcon)
            w.setMinimumContentsLength(8)
            w.setStyleSheet(input_style)

        self.qty = QDoubleSpinBox()
        self.qty.setRange(0.1, 9999)
        self.qty.setDecimals(2)
        self.qty.setValue(1)
        self.qty.setMinimumHeight(44)
        self.qty.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
        self.qty.setStyleSheet(input_style)
        self.price_label = QLabel("Harga/Kg : Rp0")
        self.price_label.setStyleSheet(f"color:#3F5F8F;font-size:14px;{font}")
        qty_row = QHBoxLayout()
        qty_row.addWidget(self.qty, 1)
        qty_row.addWidget(self.price_label, 1)

        self.estimasi = QLabel("📅  Estimasi selesai: 2 hari")
        self.estimasi.setStyleSheet(f"""
            background:#EAF4FF; color:#10316B; border-radius:12px;
            padding:12px; font-size:14px; font-weight:600; {font}
        """)

        self.express = QCheckBox("⚡ Express (+50%)")
        self.express.setStyleSheet(f"""
            QCheckBox {{ color:#10316B; font-size:14px;
                font-weight:600; {font} }}
            QCheckBox::indicator {{ width:20px; height:20px;
                border-radius:6px; border:2px solid #1787D9;
                background:white; }}
            QCheckBox::indicator:checked {{ background:#1787D9; }}
        """)

        self.total = QLabel("Rp0")
        self.total.setStyleSheet(
            f"font-size:26px;font-weight:bold;color:#10316B;{font}")
        total_frame = QFrame()
        total_frame.setStyleSheet("""
            background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #DCEEFF, stop:1 #BFE3FF);
            border-radius:14px;
        """)
        total_layout = QHBoxLayout(total_frame)
        total_layout.setContentsMargins(18, 12, 18, 12)
        total_text = QLabel("Total")
        total_text.setStyleSheet(
            f"font-size:16px;font-weight:bold;color:#10316B;{font}")
        total_layout.addWidget(total_text)
        total_layout.addStretch()
        total_layout.addWidget(self.total)

        reset_btn = QPushButton("↻  Reset")
        save_btn = QPushButton("💾  Simpan Transaksi")
        for btn in (reset_btn, save_btn):
            btn.setMinimumHeight(46)
            btn.setCursor(Qt.PointingHandCursor)
        reset_btn.setStyleSheet(f"""
            QPushButton {{ background:white; color:#10316B;
                border:1px solid #C5DFF5; border-radius:12px;
                font-size:14px; font-weight:bold; {font} }}
            QPushButton:hover {{ background:#EAF4FF; }}
        """)
        save_btn.setStyleSheet(f"""
            QPushButton {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #2FA8F5, stop:1 #1273C9); color:white; border:none;
                border-radius:12px; font-size:14px; font-weight:bold; {font} }}
            QPushButton:hover {{ background:#0B6FBA; }}
        """)
        save_btn.setGraphicsEffect(self.shadow())
        reset_btn.clicked.connect(self.reset)
        save_btn.clicked.connect(lambda: safely(self, self.save))
        button_row = QHBoxLayout()
        button_row.setSpacing(12)
        button_row.addWidget(reset_btn, 1)
        button_row.addWidget(save_btn, 1)

        for teks, widget in [("Pilih Pelanggan", self.customer),
                             ("Jenis Layanan", self.service)]:
            lab = QLabel(teks)
            lab.setStyleSheet(label_style)
            form.addWidget(lab)
            form.addWidget(widget)
        self.qty_label = QLabel("Berat (Kg)")
        self.qty_label.setStyleSheet(label_style)
        form.addWidget(self.qty_label)
        form.addLayout(qty_row)
        form.addWidget(self.estimasi)

        parfum_row = QHBoxLayout()
        parfum_lab = QLabel("🌸 Parfum")
        parfum_lab.setStyleSheet(label_style)
        parfum_row.addWidget(parfum_lab)
        parfum_row.addWidget(self.parfum, 1)
        parfum_row.addWidget(self.express)
        form.addLayout(parfum_row)
        form.addWidget(total_frame)
        form.addLayout(button_row)

        # kartu layanan cepat
        quick_title = QLabel("Pilih Layanan Lainnya")
        quick_title.setStyleSheet(
            f"font-size:15px;font-weight:bold;color:#10316B;{font}")
        form.addWidget(quick_title)
        self.quick_row = QHBoxLayout()
        self.quick_row.setSpacing(10)
        form.addLayout(self.quick_row)
        form.addStretch()

        # ===== KANAN =====
        detail = QFrame()
        detail.setObjectName("panel")
        detail.setFixedWidth(270)
        detail.setGraphicsEffect(self.shadow())
        side = QVBoxLayout(detail)
        side.setContentsMargins(18, 16, 18, 16)
        side.setSpacing(6)

        detail_title = QLabel("Detail Transaksi")
        detail_title.setStyleSheet(
            f"font-size:16px;font-weight:bold;color:#10316B;{font}")
        side.addWidget(detail_title)
        self.detail_icon = picture("maskot_keranjang.png", 150, "🧺")
        icon_row = QHBoxLayout()
        icon_row.addStretch()
        icon_row.addWidget(self.detail_icon)
        icon_row.addStretch()
        side.addLayout(icon_row)

        self.detail_name = QLabel("-")
        self.detail_name.setAlignment(Qt.AlignCenter)
        self.detail_name.setWordWrap(True)
        self.detail_name.setStyleSheet(
            f"font-size:17px;font-weight:bold;color:#10316B;{font}")
        self.detail_qty = QLabel("-")
        self.detail_qty.setAlignment(Qt.AlignCenter)
        self.detail_qty.setStyleSheet(f"color:#3F5F8F;font-size:14px;{font}")
        self.detail_price = QLabel("Rp0")
        self.detail_price.setAlignment(Qt.AlignCenter)
        self.detail_price.setStyleSheet(
            f"font-size:17px;font-weight:bold;color:#10316B;{font}")
        side.addWidget(self.detail_name)
        side.addWidget(self.detail_qty)
        side.addWidget(self.detail_price)
        side.addSpacing(10)

        self.rows = {}
        for key, teks in [("subtotal", "Subtotal"), ("parfum", "Parfum"),
                          ("express", "Express"), ("total", "Total Bayar")]:
            row = QHBoxLayout()
            a = QLabel(teks)
            b = QLabel("Rp0")
            bold = "font-weight:bold;" if key == "total" else ""
            a.setStyleSheet(f"color:#3F5F8F;font-size:14px;{bold}{font}")
            b.setStyleSheet(f"color:#10316B;font-size:14px;{bold}{font}")
            row.addWidget(a)
            row.addStretch()
            row.addWidget(b)
            side.addLayout(row)
            self.rows[key] = b
        side.addStretch()

        columns.addWidget(form_frame, 1)
        columns.addWidget(detail)
        self.box.addLayout(columns, 1)

        self.service.currentIndexChanged.connect(self.update_detail)
        self.qty.valueChanged.connect(self.update_detail)
        self.parfum.currentIndexChanged.connect(self.update_detail)
        self.express.toggled.connect(self.update_detail)

    def _shadow(self, Effect, Color):
        s = Effect(self)
        s.setBlurRadius(24)
        s.setOffset(0, 6)
        s.setColor(Color(23, 135, 217, 55))
        return s

    def refresh(self):
        self.customer.clear()
        for key, name in self.db.query(
                "SELECT id,nama FROM pelanggan ORDER BY nama"):
            self.customer.addItem(name, key)
        self.service.clear()
        services = self.db.query(
            "SELECT id,nama,harga,satuan FROM layanan ORDER BY nama")
        for key, name, price, unit in services:
            self.service.addItem(name, (key, name, int(price), unit))

        while self.quick_row.count():
            item = self.quick_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        icons = {"cuci": "🧺", "setrika": "👕", "sepatu": "👟",
                 "bed": "🛏️", "tas": "👜", "helm": "🪖"}
        for i, (key, name, price, unit) in enumerate(services[:4]):
            icon = next((v for k, v in icons.items()
                         if k in name.lower()), "✨")
            btn = QPushButton(f"{icon}\n{name}\n{rp(price)}/{unit}")
            btn.setMinimumHeight(86)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton { background:white; color:#10316B;
                    border:1px solid #D6E9FA; border-radius:14px;
                    font-family:'Segoe UI'; font-size:12px;
                    font-weight:600; padding:6px; }
                QPushButton:hover { background:#EAF4FF;
                    border:2px solid #69B8F1; }
            """)
            btn.clicked.connect(
                lambda checked=False, idx=i:
                self.service.setCurrentIndex(idx))
            self.quick_row.addWidget(btn, 1)
        self.update_detail()

    def hitung(self):
        data = self.service.currentData()
        if not data:
            return 0, 0, 0, 0
        _, _, price, _ = data
        subtotal = round(price * self.qty.value())
        parfum = round(2000 * self.qty.value()) \
            if self.parfum.currentIndex() == 1 else 0
        express = round(subtotal * 0.5) if self.express.isChecked() else 0
        return subtotal, parfum, express, subtotal + parfum + express

    def update_detail(self, *_):
        data = self.service.currentData()
        if not data:
            return
        _, name, price, unit = data
        if unit == "pcs":
            self.qty_label.setText("Jumlah (Pcs)")
            self.qty.setDecimals(0)
            self.qty.setSingleStep(1)
        else:
            self.qty_label.setText("Berat (Kg)")
            self.qty.setDecimals(2)
            self.qty.setSingleStep(0.5)

        subtotal, parfum, express, total = self.hitung()
        self.price_label.setText(f"Harga/{unit.capitalize()} : {rp(price)}")
        self.total.setText(rp(total))

        lower = name.lower()
        if self.express.isChecked() or "kilat" in lower:
            estimasi = "Hari ini"
        elif "ekspres" in lower or "express" in lower:
            estimasi = "Besok"
        else:
            estimasi = "2 hari"
        self.estimasi.setText(f"📅  Estimasi selesai: {estimasi}")
        
        self.detail_name.setText(name)
        self.detail_qty.setText(f"{self.qty.value():g} {unit.capitalize()}")
        self.detail_price.setText(rp(subtotal))
        self.rows["subtotal"].setText(rp(subtotal))
        self.rows["parfum"].setText(rp(parfum))
        self.rows["express"].setText(rp(express))
        self.rows["total"].setText(rp(total))

    def reset(self):
        self.qty.setValue(1)
        self.parfum.setCurrentIndex(0)
        self.express.setChecked(False)
        if self.customer.count():
            self.customer.setCurrentIndex(0)
        if self.service.count():
            self.service.setCurrentIndex(0)
        self.update_detail()

    def save(self):
        customer = self.customer.currentData()
        data = self.service.currentData()
        if not customer:
            raise ValueError("Pilih pelanggan terlebih dahulu.")
        if not data:
            raise ValueError("Pilih layanan terlebih dahulu.")
        key, name, price, unit = data
        qty = self.qty.value()
        _, _, _, total = self.hitung()

        def work(cur):
            cur.execute(
                "INSERT INTO transaksi(pelanggan_id,total) VALUES(?,?)",
                (customer, total))
            transaction_id = cur.lastrowid
            cur.execute(
                "INSERT INTO detail_transaksi"
                "(transaksi_id,layanan_id,jumlah,harga,subtotal) "
                "VALUES(?,?,?,?,?)",
                (transaction_id, key, qty, price, total))
            return transaction_id

        transaction_id = self.db.transaction(work)
        QMessageBox.information(
            self, "Transaksi Berhasil",
            f"Transaksi #{transaction_id} berhasil disimpan.\n"
            f"{name} - {qty:g} {unit}\n"
            f"Total pembayaran: {rp(total)}\n"
            "Silakan lakukan pembayaran melalui menu Riwayat.")
        self.reset()


class StatusPage(Page):
    title = "Status Laundry"

    # status: (ikon, warna latar, warna teks, progres, tombol lanjut)
    INFO = {
        "Menunggu": ("⏳", "#FFF1D6", "#B7791F", "●○○○", "▶ Proses"),
        "Diproses": ("⚙️", "#DDF1FF", "#1273C9", "●●○○", "✔ Selesaikan"),
        "Selesai": ("✅", "#DDF9EE", "#12825A", "●●●○", "📦 Serahkan"),
        "Sudah Diambil": ("📦", "#EEE6FF", "#7444E0", "●●●●", None),
    }

    def build(self):
        self.box.setContentsMargins(20, 12, 20, 16)
        self.box.setSpacing(14)

        subtitle = QLabel(
            "Klik kartu untuk menyaring, klik tombol untuk "
            "memajukan status cucian."
        )
        subtitle.setStyleSheet("color:#6484A5;font-size:14px;")
        self.box.addWidget(subtitle)

        # KARTU STATISTIK (BISA DIKLIK)
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.status_cards = {}

        for status, (icon, bg, fg, _, _) in self.INFO.items():
            card = QPushButton()
            card.setCheckable(True)
            card.setMinimumHeight(92)
            card.setCursor(Qt.PointingHandCursor)
            card.setStyleSheet(
                f"QPushButton{{background:{bg};color:{fg};"
                "border:2px solid transparent;border-radius:16px;"
                "font-size:18px;font-weight:bold;"
                "text-align:left;padding:10px 18px;}"
                f"QPushButton:hover{{border-color:{fg};}}"
                f"QPushButton:checked{{background:{fg};color:white;}}"
            )
            card.clicked.connect(
                lambda checked, s=status: self.pick_status(s, checked)
            )
            stats.addWidget(card)
            self.status_cards[status] = card

        self.box.addLayout(stats)

        # PENCARIAN DAN FILTER
        tools = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Cari nama pelanggan...")
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumHeight(40)
        self.search.textChanged.connect(
            lambda: safely(self, self.refresh)
        )

        self.filter = QComboBox()
        self.filter.setMinimumHeight(40)
        self.filter.addItem("Semua Status")
        self.filter.addItems(STATUS)
        self.filter.currentIndexChanged.connect(
            lambda: safely(self, self.refresh)
        )

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setMinimumHeight(40)
        refresh_btn.clicked.connect(
            lambda: safely(self, self.refresh)
        )

        tools.addWidget(self.search, 1)
        tools.addWidget(self.filter)
        tools.addWidget(refresh_btn)
        self.box.addLayout(tools)

        # TABEL
        self.grid = QTableWidget()
        self.grid.setColumnCount(8)
        self.grid.setHorizontalHeaderLabels([
            "ID", "Pelanggan", "Tanggal Masuk", "Total",
            "Pembayaran", "Status", "Progres", "Aksi"
        ])
        self.grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.grid.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.grid.setSelectionMode(QAbstractItemView.SingleSelection)
        self.grid.setShowGrid(False)
        self.grid.setAlternatingRowColors(True)
        self.grid.verticalHeader().setVisible(False)
        self.grid.verticalHeader().setDefaultSectionSize(54)

        header = self.grid.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.Fixed)
        self.grid.setColumnWidth(7, 230)

        self.grid.setStyleSheet("""
            QTableWidget {
                background:white;
                border:1px solid #D5E8F7;
                border-radius:14px;
                alternate-background-color:#F6FAFF;
                color:#123B73;
                selection-background-color:#CFE8FF;
                selection-color:#123B73;
            }
            QHeaderView::section {
                background:#123B73;
                color:white;
                padding:12px;
                border:none;
                font-weight:bold;
            }
        """)
        self.box.addWidget(self.grid, 1)

        self.info = QLabel()
        self.info.setAlignment(Qt.AlignCenter)
        self.info.setStyleSheet("color:#6484A5;")
        self.box.addWidget(self.info)

    def pick_status(self, status, checked):
        self.filter.setCurrentText(
            status if checked else "Semua Status"
        )

    def refresh(self):
        selected = self.filter.currentText()

        for status, card in self.status_cards.items():
            count = self.db.query(
                "SELECT COUNT(*) FROM transaksi WHERE status=?",
                (status,)
            )[0][0]
            card.setText(
                f"{self.INFO[status][0]}  {status}\n{count} cucian"
            )
            card.setChecked(status == selected)

        sql = """
            SELECT t.id, p.nama, t.tanggal, t.total,
                   COALESCE(SUM(b.jumlah),0), t.status
            FROM transaksi t
            JOIN pelanggan p ON p.id=t.pelanggan_id
            LEFT JOIN pembayaran b ON b.transaksi_id=t.id
            WHERE p.nama LIKE ?
        """
        args = [f"%{self.search.text()}%"]

        if selected != "Semua Status":
            sql += " AND t.status=?"
            args.append(selected)

        sql += """
            GROUP BY t.id,p.nama,t.tanggal,t.total,t.status
            ORDER BY t.id DESC
        """

        rows = self.db.query(sql, tuple(args))

        self.grid.setRowCount(0)
        self.grid.setRowCount(len(rows))

        for r, row in enumerate(rows):
            key, name, date, total, paid, status = row
            icon, bg, fg, progress, next_text = self.INFO.get(
                status, ("", "#FFFFFF", "#123B73", "", None)
            )
            lunas = paid >= total

            values = [
                f"#{key}", str(name), str(date), rp(total),
                "✔ Lunas" if lunas else "✖ Belum Lunas",
                f"{icon} {status}", progress
            ]

            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)

                if col == 4:
                    item.setForeground(
                        QColor("#12825A" if lunas else "#C73652")
                    )
                elif col == 5:
                    item.setBackground(QColor(bg))
                    item.setForeground(QColor(fg))
                elif col == 6:
                    item.setForeground(QColor(fg))

                self.grid.setItem(r, col, item)

            action = QWidget()
            layout = QHBoxLayout(action)
            layout.setContentsMargins(6, 6, 6, 6)

            if next_text:
                next_btn = QPushButton(next_text)
                next_btn.setStyleSheet(
                    "background:#1787D9;color:white;border:none;"
                    "border-radius:8px;padding:8px;font-weight:bold;"
                )
                next_btn.clicked.connect(
                    lambda checked=False, k=key, s=status, p=lunas:
                    safely(self, lambda: self.next_status(k, s, p))
                )
                layout.addWidget(next_btn, 1)

            edit_btn = QPushButton("✏️ Ubah")
            edit_btn.setStyleSheet(
                "background:#DDEEFF;color:#123B73;border:none;"
                "border-radius:8px;padding:8px;"
            )
            edit_btn.clicked.connect(
                lambda checked=False, k=key, s=status:
                safely(self, lambda: self.change_status(k, s))
            )
            layout.addWidget(edit_btn)

            self.grid.setCellWidget(r, 7, action)

        self.info.setText(
            f"Menampilkan {len(rows)} transaksi" if rows
            else "Tidak ada cucian yang cocok. "
                 "Coba ubah pencarian atau filter."
        )

    def next_status(self, key, current_status, lunas):
        names = list(self.INFO)
        new_status = names[names.index(current_status) + 1]
        message = f"Ubah transaksi #{key} menjadi {new_status}?"

        if new_status == "Sudah Diambil" and not lunas:
            message += "\n\n⚠️ Pembayaran belum lunas."

        answer = QMessageBox.question(
            self, "Konfirmasi", message,
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:
            self.save_status(key, new_status)

    def change_status(self, key, current_status):
        dialog = QDialog(self)
        dialog.setWindowTitle("Ubah Status Laundry")
        dialog.resize(380, 220)

        layout = QVBoxLayout(dialog)

        title = QLabel(f"Transaksi #{key}")
        title.setStyleSheet(
            "font-size:20px;font-weight:bold;color:#123B73;"
        )

        choice = QComboBox()
        choice.addItems(STATUS)
        choice.setCurrentText(current_status)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(title)
        layout.addWidget(QLabel(f"Status saat ini: {current_status}"))
        layout.addWidget(QLabel("Pilih Status Baru"))
        layout.addWidget(choice)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.Accepted:
            return

        new_status = choice.currentText()

        if new_status != current_status:
            self.save_status(key, new_status)

    def save_status(self, key, new_status):
        self.db.execute(
            "UPDATE transaksi SET status=? WHERE id=?",
            (new_status, key)
        )
        QMessageBox.information(
            self, "Berhasil",
            "Status laundry berhasil diperbarui."
        )
        self.refresh()

# ============================================================
# RIWAYAT, PEMBAYARAN, LAPORAN, DAN PENGATURAN
# REZKY LAUNDRY
# ============================================================

TEMA = """
QFrame#panel {
    background:white; border:1px solid #D6E9FA; border-radius:16px; }
QFrame#panel QLabel { background:transparent; color:#123B73; }
QLineEdit, QComboBox, QDateEdit, QSpinBox {
    background:white; color:#123B73; border:1px solid #BBD9F3;
    border-radius:10px; padding:0 12px; min-height:40px; font-size:14px; }
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus {
    border:2px solid #1787D9; }
QPushButton {
    background:#E3F1FF; color:#123B73; border:none; border-radius:10px;
    min-height:42px; padding:0 18px; font-weight:bold; }
QPushButton:hover { background:#C9E4FF; }
QTableWidget, QTableView {
    background:white; color:#123B73; border:1px solid #D6E9FA;
    border-radius:14px; alternate-background-color:#F5FAFF;
    selection-background-color:#CFE8FF; selection-color:#123B73; }
QHeaderView::section {
    background:#123B73; color:white; border:none;
    padding:12px; font-weight:bold; }
"""


def buat_banner(judul, keterangan, gambar=""):
    banner = QFrame()
    banner.setObjectName("banner")
    banner.setStyleSheet(
        "QFrame#banner{border-radius:18px;background:qlineargradient("
        "x1:0,y1:0,x2:1,y2:0,stop:0 #123B73,stop:1 #1FA2E8);}"
        "QFrame#banner QLabel{background:transparent;color:white;}"
    )
    luar = QHBoxLayout(banner)
    luar.setContentsMargins(22, 12, 22, 12)
    isi = QVBoxLayout()
    isi.setSpacing(2)
    atas = QLabel(judul)
    atas.setStyleSheet("font-size:23px;font-weight:bold;")
    bawah = QLabel(keterangan)
    bawah.setStyleSheet("font-size:13px;")
    isi.addWidget(atas)
    isi.addWidget(bawah)
    luar.addLayout(isi, 1)
    if gambar:
        luar.addWidget(picture(gambar, 80, "🦦"))
    return banner

def tombol_utama(teks, aksi):
    tombol = button(teks, aksi)
    tombol.setStyleSheet(
        "QPushButton{background:#1787D9;color:white;border:none;"
        "border-radius:10px;min-height:42px;font-weight:bold;}"
        "QPushButton:hover{background:#0B6FBA;}"
    )
    return tombol


def gaya_tabel(grid):
    grid.setAlternatingRowColors(True)
    grid.setShowGrid(False)
    grid.setSelectionBehavior(QAbstractItemView.SelectRows)
    grid.verticalHeader().setVisible(False)
    grid.verticalHeader().setDefaultSectionSize(44)
    grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)


def warnai_status(grid):
    warna = {
        "Lunas": "#12825A",
        "Belum Lunas": "#C73652",
        "Menunggu": "#B7791F",
        "Diproses": "#1273C9",
        "Selesai": "#12825A",
        "Sudah Diambil": "#7444E0"
    }

    for baris in range(grid.rowCount()):
        for kolom in range(grid.columnCount()):
            item = grid.item(baris, kolom)

            if item and item.text() in warna:
                item.setForeground(QColor(warna[item.text()]))


class Filtered(Page):
    """Induk halaman yang menggunakan pencarian dan filter tanggal."""

    def build(self):
        self.setStyleSheet(TEMA)
        self.box.setContentsMargins(20, 16, 20, 16)
        self.box.setSpacing(14)

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "🔍 Cari nama pelanggan atau ID transaksi..."
        )

        self.start = QDateEdit()
        self.start.setCalendarPopup(True)
        self.start.setDisplayFormat("dd MMM yyyy")
        self.start.setDate(QDate.currentDate().addMonths(-1))

        self.end = QDateEdit()
        self.end.setCalendarPopup(True)
        self.end.setDisplayFormat("dd MMM yyyy")
        self.end.setDate(QDate.currentDate())

        self.filter_status = QComboBox()
        self.filter_status.addItems(["Semua Status"] + STATUS)

        self.search.returnPressed.connect(self.refresh)
        self.filter_status.currentIndexChanged.connect(self.refresh)

        tools = QHBoxLayout()
        tools.addWidget(self.search, 2)
        tools.addWidget(self.start)
        tools.addWidget(self.end)
        tools.addWidget(self.filter_status)
        tools.addWidget(tombol_utama("Tampilkan", self.refresh))

        self.box.addLayout(tools)

        self.grid = table()
        self.box.addWidget(self.grid, 1)
        gaya_tabel(self.grid)

    def period(self):
        return (
            self.start.date().toString("yyyy-MM-dd"),
            self.end.date().toString("yyyy-MM-dd")
        )

    def filtered_rows(self):
        start, end = self.period()

        if start > end:
            raise ValueError("Tanggal awal tidak boleh melebihi tanggal akhir.")

        sql = """
            SELECT t.id, p.nama, t.tanggal, t.total,
                   COALESCE(SUM(b.jumlah), 0), t.status
            FROM transaksi t
            JOIN pelanggan p ON p.id=t.pelanggan_id
            LEFT JOIN pembayaran b ON b.transaksi_id=t.id
            WHERE DATE(t.tanggal) BETWEEN ? AND ?
        """
        args = [start, end]

        keyword = self.search.text().strip()

        if keyword:
            sql += " AND (p.nama LIKE ? OR CAST(t.id AS CHAR) LIKE ?)"
            args.extend([f"%{keyword}%", f"%{keyword}%"])

        status = self.filter_status.currentText()

        if status != "Semua Status":
            sql += " AND t.status=?"
            args.append(status)

        sql += """
            GROUP BY t.id, p.nama, t.tanggal, t.total, t.status
            ORDER BY t.id DESC
        """

        return self.db.query(sql, tuple(args))

    def refresh(self):
        rows = []

        for key, name, date, total, paid, status in self.filtered_rows():
            rows.append((
                key,
                name,
                str(date),
                rp(total),
                rp(paid),
                "Lunas" if paid >= total else "Belum Lunas",
                status
            ))

        fill(
            self.grid,
            [
                "ID", "Pelanggan", "Tanggal", "Total",
                "Dibayar", "Pembayaran", "Status"
            ],
            rows
        )
        warnai_status(self.grid)


# ============================================================
# RIWAYAT TRANSAKSI
# ============================================================

class History(Filtered):
    title = "Riwayat Transaksi"

    def build(self):
        super().build()

        self.box.insertWidget(0, buat_banner(
            "📋 Riwayat Transaksi",
            "Klik dua kali pada baris untuk melihat detail"
        ))

        actions = QHBoxLayout()
        actions.addWidget(
            button("👁️ Detail Transaksi", self.detail)
        )
        actions.addWidget(
            tombol_utama("🧾 Cetak Nota PDF", self.print_receipt)
        )
        actions.addWidget(
            button("🔄 Refresh", self.refresh)
        )
        self.box.addLayout(actions)

        self.grid.doubleClicked.connect(
            lambda *_: safely(self, self.detail)
        )

    def receipt(self, key):
        shop_rows = self.db.query(
            "SELECT nama_usaha,alamat,telepon "
            "FROM pengaturan WHERE id=1"
        )

        shop = (
            shop_rows[0]
            if shop_rows
            else ("Rezky Laundry", "", "")
        )

        rows = self.db.query(
            """
            SELECT p.nama,t.total
            FROM transaksi t
            JOIN pelanggan p ON p.id=t.pelanggan_id
            WHERE t.id=?
            """,
            (key,)
        )

        if not rows:
            raise ValueError("Transaksi tidak ditemukan.")

        name, total = rows[0]

        items = self.db.query(
            """
            SELECT l.nama,d.jumlah,d.subtotal
            FROM detail_transaksi d
            JOIN layanan l ON l.id=d.layanan_id
            WHERE d.transaksi_id=?
            """,
            (key,)
        )

        paid = self.db.query(
            "SELECT COALESCE(SUM(jumlah),0) "
            "FROM pembayaran WHERE transaksi_id=?",
            (key,)
        )[0][0]

        escape = lambda value: html.escape(str(value or ""))

        lines = ""

        for service, qty, subtotal in items:
            lines += (
                "<tr>"
                f"<td>{escape(service)}</td>"
                f"<td align='center'>{escape(qty)}</td>"
                f"<td align='right'>{rp(subtotal)}</td>"
                "</tr>"
            )

        remaining = max(0, int(total) - int(paid))
        status_color = "#12825A" if remaining == 0 else "#C73652"

        body = f"""
        <h2 style="color:#1687ED;text-align:center;">
            {escape(shop[0])}
        </h2>

        <p style="text-align:center;">
            {escape(shop[1])}<br>
            {escape(shop[2])}
        </p>

        <hr>

        <h3>Nota Transaksi #{key}</h3>
        <p>Pelanggan: {escape(name)}</p>

        <table width="100%" border="1" cellspacing="0" cellpadding="6">
            <tr bgcolor="#DCEEFF">
                <th>Layanan</th>
                <th>Jumlah</th>
                <th>Subtotal</th>
            </tr>
            {lines}
        </table>

        <h3 align="right">Total: {rp(total)}</h3>
        <p align="right">Dibayar: {rp(paid)}<br>
        Sisa Tagihan: {rp(remaining)}</p>

        <h2 style="color:{status_color};text-align:center;">
            {"LUNAS" if remaining == 0 else "BELUM LUNAS"}
        </h2>

        <p style="text-align:center;">
            Terima kasih telah menggunakan Rezky Laundry.
        </p>
        """

        return body, remaining

    def detail(self):
        key = selected_id(self.grid)
        body, remaining = self.receipt(key)

        dialog = QDialog(self)
        dialog.setWindowTitle("Detail Transaksi")
        dialog.resize(500, 550)

        layout = QVBoxLayout(dialog)

        view = QTextBrowser()
        view.setHtml(body)
        layout.addWidget(view)

        layout.addWidget(
            QLabel(f"Sisa pembayaran: {rp(remaining)}")
        )

        layout.addWidget(
            tombol_utama(
                "Simpan Nota PDF",
                lambda: save_pdf(
                    dialog,
                    self.receipt(key)[0],
                    f"nota-{key}.pdf"
                )
            )
        )

        dialog.exec()

    def print_receipt(self):
        key = selected_id(self.grid)
        body, _ = self.receipt(key)
        save_pdf(self, body, f"nota-{key}.pdf")


# ============================================================
# PEMBAYARAN
# ============================================================

class Payments(Page):
    title = "Pembayaran"

    def build(self):
        self.setStyleSheet(TEMA)
        self.box.setContentsMargins(20, 16, 20, 16)
        self.box.setSpacing(12)

        self.box.addWidget(buat_banner(
            "💳 Pembayaran Laundry",
            "Kelola pembayaran dan pelunasan transaksi pelanggan"
        ))

        # RINGKASAN PEMBAYARAN
        cards = QHBoxLayout()

        self.total_label = QLabel("Total Tagihan\nRp0")
        self.paid_label = QLabel("Sudah Dibayar\nRp0")
        self.remaining_label = QLabel("Sisa Tagihan\nRp0")

        for label, color in [
            (self.total_label, "#1787D9"),
            (self.paid_label, "#16A66A"),
            (self.remaining_label, "#D9467A")
        ]:
            label.setAlignment(Qt.AlignCenter)
            label.setMinimumHeight(80)
            label.setStyleSheet(
                f"background:{color};color:white;border-radius:16px;"
                "font-size:19px;font-weight:bold;"
            )
            cards.addWidget(label)

        self.box.addLayout(cards)

        # PILIH TRANSAKSI
        form_frame = QFrame()
        form_frame.setObjectName("panel")
        form = QFormLayout(form_frame)

        self.transaction = QComboBox()
        self.transaction.currentIndexChanged.connect(
            self.update_details
        )

        self.method = QComboBox()
        self.method.addItems(["Tunai", "Transfer", "QRIS"])

        self.amount = QSpinBox()
        self.amount.setRange(0, 1000000000)
        self.amount.setPrefix("Rp ")

        form.addRow("Pilih Transaksi", self.transaction)
        form.addRow("Metode Pembayaran", self.method)
        form.addRow("Jumlah Bayar", self.amount)

        self.box.addWidget(form_frame)

        # DETAIL TAGIHAN
        self.detail_label = QLabel()
        self.detail_label.setWordWrap(True)
        self.detail_label.setStyleSheet(
            "background:#FFF8E6;color:#123B73;"
            "border:1px dashed #E0B252;border-radius:14px;"
            "padding:12px;font-size:14px;"
        )
        self.box.addWidget(self.detail_label)

        actions = QHBoxLayout()
        actions.addWidget(
            tombol_utama("💾 Simpan Pembayaran", self.save)
        )
        actions.addWidget(
            button("🔄 Refresh", self.refresh)
        )
        self.box.addLayout(actions)

        self.grid = table()
        self.grid.setMinimumHeight(150)
        self.box.addWidget(self.grid, 1)
        gaya_tabel(self.grid)

    def refresh(self):
        current = self.transaction.currentData()

        rows = self.db.query(
            """
            SELECT t.id,p.nama,t.total,
                   COALESCE(SUM(b.jumlah),0)
            FROM transaksi t
            JOIN pelanggan p ON p.id=t.pelanggan_id
            LEFT JOIN pembayaran b ON b.transaksi_id=t.id
            GROUP BY t.id,p.nama,t.total
            ORDER BY t.id DESC
            """
        )

        self.transaction.blockSignals(True)
        self.transaction.clear()

        display_rows = []
        total_bill = 0
        total_paid = 0

        for key, name, total, paid in rows:
            total_bill += int(total)
            total_paid += int(paid)
            remaining = max(0, int(total) - int(paid))

            self.transaction.addItem(
                f"#{key} - {name} - {rp(remaining)}",
                key
            )

            display_rows.append((
                key,
                name,
                rp(total),
                rp(paid),
                rp(remaining),
                "Lunas" if remaining == 0 else "Belum Lunas"
            ))

        fill(
            self.grid,
            [
                "ID", "Pelanggan", "Total",
                "Dibayar", "Sisa", "Status"
            ],
            display_rows
        )
        warnai_status(self.grid)

        self.total_label.setText(
            f"Total Tagihan\n{rp(total_bill)}"
        )
        self.paid_label.setText(
            f"Sudah Dibayar\n{rp(total_paid)}"
        )
        self.remaining_label.setText(
            f"Sisa Tagihan\n{rp(max(0, total_bill-total_paid))}"
        )

        index = self.transaction.findData(current)

        if index >= 0:
            self.transaction.setCurrentIndex(index)

        self.transaction.blockSignals(False)
        self.update_details()

    def update_details(self, *_):
        key = self.transaction.currentData()

        if key is None:
            self.detail_label.setText("Belum ada transaksi.")
            self.amount.setMaximum(0)
            self.amount.setValue(0)
            return

        rows = self.db.query(
            """
            SELECT t.total,COALESCE(SUM(b.jumlah),0)
            FROM transaksi t
            LEFT JOIN pembayaran b ON b.transaksi_id=t.id
            WHERE t.id=?
            GROUP BY t.id,t.total
            """,
            (key,)
        )

        if not rows:
            return

        total, paid = rows[0]
        remaining = max(0, int(total) - int(paid))

        self.detail_label.setText(
            f"Transaksi #{key}   |   Total: {rp(total)}\n"
            f"Sudah dibayar: {rp(paid)}   |   "
            f"Sisa tagihan: {rp(remaining)}"
        )

        self.amount.setMaximum(remaining)
        self.amount.setValue(remaining)

    def save(self):
        key = self.transaction.currentData()

        if key is None:
            raise ValueError("Pilih transaksi terlebih dahulu.")

        amount = self.amount.value()

        if amount <= 0:
            raise ValueError(
                "Jumlah pembayaran harus lebih dari 0."
            )

        method = self.method.currentText()

        def work(cur):
            cur.execute(
                """
                SELECT total
                FROM transaksi
                WHERE id=?
                """,
                (key,)
            )

            row = cur.fetchone()

            if not row:
                raise ValueError("Transaksi tidak ditemukan.")

            total = int(row[0])

            cur.execute(
                """
                SELECT COALESCE(SUM(jumlah),0)
                FROM pembayaran
                WHERE transaksi_id=?
                """,
                (key,)
            )

            paid = int(cur.fetchone()[0])
            remaining = max(0, total - paid)

            if amount > remaining:
                raise ValueError(
                    "Jumlah bayar melebihi sisa tagihan."
                )

            cur.execute(
                """
                INSERT INTO pembayaran(
                    transaksi_id,jumlah,metode
                )
                VALUES(?,?,?)
                """,
                (key, amount, method)
            )

        self.db.transaction(work)

        QMessageBox.information(
            self,
            "Pembayaran Berhasil",
            f"Pembayaran {rp(amount)} berhasil disimpan."
        )

        self.refresh()


# ============================================================
# LAPORAN
# ============================================================

class Report(Filtered):
    title = "Laporan"

    def build(self):
        super().build()

        self.box.insertWidget(0, buat_banner(
            "📊 Laporan Rezky Laundry",
                       "Pantau pendapatan dan layanan terlaris",
            "otter_laptop.png"
        ))

        self.summary = QLabel()
        self.summary.setWordWrap(True)
        self.summary.setStyleSheet(
            "background:white;color:#123B73;"
            "border:1px solid #D6E9FA;border-left:8px solid #1787D9;"
            "border-radius:14px;padding:14px;"
            "font-size:16px;font-weight:bold;"
        )
        self.box.insertWidget(2, self.summary)

        actions = QHBoxLayout()
        actions.addWidget(
            tombol_utama("📁 Ekspor CSV", self.export)
        )
        actions.addWidget(
            button("🔄 Refresh", self.refresh)
        )
        self.box.addLayout(actions)

    def refresh(self):
        super().refresh()

        start, end = self.period()

        income = self.db.query(
            """
            SELECT COALESCE(SUM(jumlah),0)
            FROM pembayaran
            WHERE DATE(tanggal) BETWEEN ? AND ?
            """,
            (start, end)
        )[0][0]

        best = self.db.query(
            """
            SELECT l.nama,COUNT(*) AS jumlah
            FROM detail_transaksi d
            JOIN layanan l ON l.id=d.layanan_id
            JOIN transaksi t ON t.id=d.transaksi_id
            WHERE DATE(t.tanggal) BETWEEN ? AND ?
            GROUP BY l.id,l.nama
            ORDER BY jumlah DESC
            LIMIT 3
            """,
            (start, end)
        )

        popular = ", ".join(
            f"{name} ({count}x)"
            for name, count in best
        )

        if not popular:
            popular = "Belum ada data"

        self.summary.setText(
            f"💰 Pendapatan Periode: {rp(income)}\n\n"
            f"🛒 Transaksi Ditampilkan: {self.grid.rowCount()}\n\n"
            f"🏆 Layanan Terlaris: {popular}"
        )

    def export(self):
        rows = self.filtered_rows()

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Simpan Laporan",
            "laporan_rezky_laundry.csv",
            "CSV (*.csv)"
        )

        if not path:
            return

        with open(
            path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.writer(file)

            writer.writerow([
                "ID", "Pelanggan", "Tanggal",
                "Total", "Dibayar", "Status"
            ])

            writer.writerows(rows)

        QMessageBox.information(
            self,
            "Berhasil",
            "Laporan berhasil diekspor."
        )


# ============================================================
# PENGATURAN
# ============================================================

class Settings(Page):
    title = "Pengaturan"

    def build(self):
        self.setStyleSheet(TEMA)
        self.box.setContentsMargins(25, 20, 25, 20)
        self.box.setSpacing(14)

        self.box.addWidget(buat_banner(
            "⚙️ Pengaturan Aplikasi",
            "Kelola informasi usaha dan keamanan akun"
        ))

        # INFORMASI USAHA
        business = QFrame()
        business.setObjectName("panel")

        business_form = QFormLayout(business)
        business_form.setContentsMargins(20, 18, 20, 18)
        business_form.setSpacing(12)

        self.shop = [QLineEdit(), QLineEdit(), QLineEdit()]

        business_form.addRow("Nama Usaha", self.shop[0])
        business_form.addRow("Alamat Usaha", self.shop[1])
        business_form.addRow("Nomor Telepon", self.shop[2])

        self.box.addWidget(QLabel("🏪 Informasi Usaha"))
        self.box.addWidget(business)

        # KEAMANAN AKUN
        security = QFrame()
        security.setObjectName("panel")

        security_form = QFormLayout(security)
        security_form.setContentsMargins(20, 18, 20, 18)
        security_form.setSpacing(12)

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setPlaceholderText(
            "Kosongkan jika tidak ingin mengganti password"
        )

        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.Password)
        self.confirm_password.setPlaceholderText(
            "Konfirmasi password baru"
        )

        security_form.addRow("Password Baru", self.password)
        security_form.addRow(
            "Konfirmasi Password", self.confirm_password
        )

        self.box.addWidget(QLabel("🔐 Keamanan Akun Admin"))
        self.box.addWidget(security)

        self.box.addWidget(
            tombol_utama("💾 Simpan Pengaturan", self.save)
        )

        self.box.addStretch()

    def refresh(self):
        rows = self.db.query(
            """
            SELECT nama_usaha,alamat,telepon
            FROM pengaturan
            WHERE id=1
            """
        )

        if rows:
            for widget, value in zip(self.shop, rows[0]):
                widget.setText(str(value or ""))

    def save(self):
        name = self.shop[0].text().strip()
        address = self.shop[1].text().strip()
        phone = self.shop[2].text().strip()

        if not name:
            raise ValueError("Nama usaha wajib diisi.")

        password = self.password.text()
        confirm = self.confirm_password.text()

        if password:
            if len(password) < 8:
                raise ValueError("Password minimal 8 karakter.")

            if password != confirm:
                raise ValueError(
                    "Konfirmasi password tidak cocok."
                )

        self.db.execute(
            """
            UPDATE pengaturan
            SET nama_usaha=?,
                alamat=?,
                telepon=?
            WHERE id=1
            """,
            (name, address, phone)
        )

        if password:
            self.db.set_password("admin", password)

        self.password.clear()
        self.confirm_password.clear()

        QMessageBox.information(
            self,
            "Pengaturan",
            "Pengaturan berhasil disimpan."
        )