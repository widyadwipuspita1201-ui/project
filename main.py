"""SkinCek - aplikasi desktop cek kulit (PySide6 + MySQL)."""
import sys, os, shutil, tempfile, time, re
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QComboBox, QGroupBox, QCheckBox, QListWidget, QProgressBar,
    QMessageBox, QFileDialog, QButtonGroup, QGridLayout)
from PySide6.QtMultimedia import QCamera, QMediaCaptureSession, QImageCapture, QMediaDevices
from PySide6.QtMultimediaWidgets import QVideoWidget
import db, analyzer

BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
CAPDIR = os.path.join(os.path.expanduser("~"), "SkinCek_captures")
os.makedirs(CAPDIR, exist_ok=True)

QSS = """
QWidget{font-family:'Fredoka','Segoe UI';font-size:14px;color:#4a1d36;background:#fff0f6}
QLabel{background:transparent}
QLineEdit,QComboBox{background:#fff;border:2px solid #ffd0e4;border-radius:12px;padding:9px}
QLineEdit:focus,QComboBox:focus{border-color:#ff5fa2}
QPushButton{background:#ff5fa2;color:#fff;border:0;border-radius:14px;padding:11px 20px;font-weight:600}
QPushButton:hover{background:#ff7ab4}
QPushButton:disabled{background:#f3b5d1}
QPushButton#ghost{background:#ffe0ee;color:#ff5fa2}
QPushButton#ghost:hover{background:#ffd0e4}
QPushButton#nav{background:transparent;color:#4a1d36;text-align:left;padding:12px 14px;font-weight:500}
QPushButton#nav:hover{background:#ffd0e4}
QPushButton#nav:checked{background:#ff5fa2;color:#fff}
QWidget#side{background:#ffe0ee}
QWidget#hero{background:#ff7ab4;border-radius:20px}
QWidget#hero QLabel{color:#fff}
QGroupBox{background:#fff;border:2px solid #ffd0e4;border-radius:18px;margin-top:14px;padding:16px 12px 10px}
QGroupBox::title{subcontrol-origin:margin;left:16px;padding:0 6px;color:#ff5fa2;font-weight:700}
QProgressBar{background:#ffe0ee;border:0;border-radius:6px;height:12px;text-align:center;color:transparent}
QProgressBar::chunk{background:#ff5fa2;border-radius:6px}
QListWidget{background:#fff;border:2px solid #ffd0e4;border-radius:16px;padding:6px}
QListWidget::item{padding:10px;border-bottom:1px solid #ffe0ee}
QCheckBox{background:transparent;padding:6px;spacing:10px}
QCheckBox::indicator{width:20px;height:20px;border-radius:6px;border:2px solid #ff5fa2;background:#fff}
QCheckBox::indicator:checked{background:#ff5fa2}
"""


def rupiah(n):
    return "Rp " + f"{int(n):,}".replace(",", ".")


def mascot(size=120):
    lb = QLabel()
    lb.setAlignment(Qt.AlignCenter)
    p = os.path.join(BASE, "assets", "mascot.png")
    if os.path.exists(p):
        lb.setPixmap(QPixmap(p).scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    else:
        lb.setText("🐰")
        lb.setStyleSheet(f"font-size:{int(size*.8)}px;background:transparent")
    return lb


def title(text, size=26):
    lb = QLabel(text)
    lb.setStyleSheet(f"font-size:{size}px;font-weight:700;color:#ff5fa2")
    return lb


def db_error(parent, e):
    QMessageBox.warning(parent, "Database",
                        "Database belum terhubung.\nNyalakan MySQL di XAMPP dan impor schema.sql.\n\n" + str(e))


# ---------------------------------------------------------------- Splash
class Splash(QWidget):
    def __init__(self):
        super().__init__()
        l = QVBoxLayout(self)
        l.setAlignment(Qt.AlignCenter)
        l.addWidget(mascot(170))
        l.addWidget(title("SkinCek", 44), alignment=Qt.AlignCenter)
        sub = QLabel("Cek kulitmu, rawat dengan cinta 💗")
        sub.setAlignment(Qt.AlignCenter)
        l.addWidget(sub)
        bar = QProgressBar()
        bar.setFixedWidth(220)
        bar.setRange(0, 100)
        l.addWidget(bar, alignment=Qt.AlignCenter)
        self.bar, self.v = bar, 0
        self.t = QTimer(self)
        self.t.timeout.connect(self.tick)

    def start(self, done):
        self.done = done
        self.t.start(25)

    def tick(self):
        self.v += 2
        self.bar.setValue(self.v)
        if self.v >= 100:
            self.t.stop()
            self.done()


# ---------------------------------------------------------------- Login
class LoginPage(QWidget):
    def __init__(self, on_ok):
        super().__init__()
        self.on_ok, self.reg = on_ok, False
        root = QHBoxLayout(self)
        left = QWidget()
        left.setObjectName("hero")
        ll = QVBoxLayout(left)
        ll.setAlignment(Qt.AlignCenter)
        ll.addWidget(mascot(180))
        h = QLabel("Hai, aku Pinky!")
        h.setStyleSheet("font-size:26px;font-weight:700")
        h.setAlignment(Qt.AlignCenter)
        s = QLabel("Temani kamu cek & rawat kulit\nsetiap hari.")
        s.setAlignment(Qt.AlignCenter)
        ll.addWidget(h)
        ll.addWidget(s)
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setAlignment(Qt.AlignCenter)
        right.setMaximumWidth(460)
        self.head = title("Masuk")
        self.name = QLineEdit(placeholderText="Nama panggilan")
        self.email = QLineEdit(placeholderText="Email")
        self.pw = QLineEdit(placeholderText="Kata sandi (min. 6 karakter)")
        self.pw.setEchoMode(QLineEdit.Password)
        self.pw.returnPressed.connect(self.submit)
        self.msg = QLabel("")
        self.msg.setStyleSheet("color:#e0245e")
        self.msg.setWordWrap(True)
        self.go = QPushButton("Masuk")
        self.go.clicked.connect(self.submit)
        self.sw = QPushButton("Belum punya akun? Daftar")
        self.sw.setObjectName("ghost")
        self.sw.clicked.connect(self.toggle)
        for w in (self.head, self.name, self.email, self.pw, self.msg, self.go, self.sw):
            rl.addWidget(w)
        self.name.hide()
        root.addWidget(left, 1)
        root.addWidget(right, 1)

    def toggle(self):
        self.reg = not self.reg
        self.name.setVisible(self.reg)
        self.head.setText("Daftar" if self.reg else "Masuk")
        self.go.setText("Buat Akun" if self.reg else "Masuk")
        self.sw.setText("Sudah punya akun? Masuk" if self.reg else "Belum punya akun? Daftar")
        self.msg.setText("")

    def submit(self):
        e, p = self.email.text().strip(), self.pw.text()
        if not re.match(r"^\S+@\S+\.\S+$", e):
            return self.msg.setText("Format email belum benar.")
        if len(p) < 6:
            return self.msg.setText("Kata sandi minimal 6 karakter.")
        try:
            if self.reg:
                ok, m = db.register(self.name.text().strip() or e.split("@")[0], e, p)
                self.msg.setText(m)
                if ok:
                    self.toggle()
                    self.msg.setText(m)
            else:
                u = db.login(e, p)
                if u:
                    self.pw.clear()
                    self.msg.setText("")
                    self.on_ok(u)
                else:
                    self.msg.setText("Email atau kata sandi salah.")
        except db.Error as ex:
            db_error(self, ex)


# ---------------------------------------------------------------- Beranda
class HomePage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell = shell
        l = QVBoxLayout(self)
        hero = QWidget()
        hero.setObjectName("hero")
        hl = QHBoxLayout(hero)
        hl.addWidget(mascot(90))
        col = QVBoxLayout()
        self.hi = QLabel()
        self.hi.setStyleSheet("font-size:24px;font-weight:700")
        col.addWidget(self.hi)
        col.addWidget(QLabel("Yuk cek kondisi kulitmu hari ini."))
        b = QPushButton("Mulai Scan")
        b.setObjectName("ghost")
        b.clicked.connect(lambda: shell.go(1))
        col.addWidget(b, alignment=Qt.AlignLeft)
        hl.addLayout(col, 1)
        l.addWidget(hero)
        g = QGridLayout()
        self.sc = QLabel("—")
        self.sc.setStyleSheet("font-size:48px;font-weight:700;color:#ff5fa2")
        self.sc.setAlignment(Qt.AlignCenter)
        self.sub = QLabel("")
        self.sub.setAlignment(Qt.AlignCenter)
        b1 = QGroupBox("Skor Kulit Terakhir")
        v1 = QVBoxLayout(b1)
        v1.addWidget(self.sc)
        v1.addWidget(self.sub)
        b2 = QGroupBox("Rutinitas Hari Ini")
        v2 = QVBoxLayout(b2)
        self.rt = QLabel("")
        self.rb = QProgressBar()
        self.rb.setRange(0, 10)
        v2.addWidget(self.rt)
        v2.addWidget(self.rb)
        b3 = QGroupBox("💡 Tips Pinky")
        v3 = QVBoxLayout(b3)
        t = QLabel("Minum air minimal 8 gelas sehari dan jangan lupa sunscreen, walau di dalam ruangan ya!")
        t.setWordWrap(True)
        v3.addWidget(t)
        g.addWidget(b1, 0, 0)
        g.addWidget(b2, 0, 1)
        g.addWidget(b3, 1, 0, 1, 2)
        l.addLayout(g)
        l.addStretch()

    def refresh(self):
        u = self.shell.user
        self.hi.setText(f"Halo, {u['name']}! 👋")
        try:
            h = db.history(u["id"])
            n = len(db.routine_done(u["id"]))
        except db.Error as e:
            return db_error(self, e)
        if h:
            self.sc.setText(str(h[-1]["score"]))
            d = h[-1]["score"] - h[-2]["score"] if len(h) > 1 else 0
            self.sub.setText(f"{h[-1]['skin_type']}  ({d:+d} dari scan sebelumnya)")
        else:
            self.sc.setText("—")
            self.sub.setText("Belum ada scan.")
        self.rt.setText(f"{n} dari 10 langkah selesai")
        self.rb.setValue(n)


# ---------------------------------------------------------------- Scan
QUIZ = [
    ("Setelah cuci muka 30 menit, kulitmu terasa...",
     ["Kering & tertarik", "Nyaman", "Berminyak di T-zone", "Berminyak semua"]),
    ("Seberapa sering jerawat muncul?", ["Hampir tidak pernah", "Kadang-kadang", "Sering"]),
    ("Rata-rata tidur per hari?", ["< 5 jam", "5–7 jam", "> 7 jam"]),
]


class ScanPage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell, self.cam = shell, None
        self.stack = QStackedWidget()
        outer = QVBoxLayout(self)
        outer.addWidget(self.stack)
        # --- form
        form = QWidget()
        fl = QHBoxLayout(form)
        left = QVBoxLayout()
        left.addWidget(title("Scan Wajah"))
        self.info = QLabel("Posisikan wajah di tengah, cahaya terang, tanpa makeup 💗")
        self.info.setWordWrap(True)
        left.addWidget(self.info)
        self.view = QVideoWidget()
        self.view.setMinimumSize(420, 320)
        left.addWidget(self.view, 1)
        fl.addLayout(left, 3)
        right = QVBoxLayout()
        box = QGroupBox("Kenali kulitmu dulu")
        bl = QVBoxLayout(box)
        self.combos = []
        for qt, opts in QUIZ:
            bl.addWidget(QLabel(qt))
            c = QComboBox()
            c.addItems(opts)
            self.combos.append(c)
            bl.addWidget(c)
        right.addWidget(box)
        self.snap = QPushButton("📷 Ambil Foto & Analisis")
        self.snap.clicked.connect(self.capture)
        up = QPushButton("🖼️ Pilih Foto dari Komputer")
        up.setObjectName("ghost")
        up.clicked.connect(self.upload)
        right.addWidget(self.snap)
        right.addWidget(up)
        right.addStretch()
        fl.addLayout(right, 2)
        self.stack.addWidget(form)
        # --- hasil
        res = QWidget()
        self.rl = QVBoxLayout(res)
        self.stack.addWidget(res)
        self.setup_camera()

    def setup_camera(self):
        cams = QMediaDevices.videoInputs()
        if not cams:
            self.info.setText("Kamera tidak ditemukan. Cek izin kamera Windows atau pilih foto dari komputer.")
            self.snap.setEnabled(False)
            return
        self.cam = QCamera(cams[0])
        self.cap = QImageCapture(self.cam)
        self.sess = QMediaCaptureSession()
        self.sess.setCamera(self.cam)
        self.sess.setVideoOutput(self.view)
        self.sess.setImageCapture(self.cap)
        self.cap.imageSaved.connect(lambda _i, p: self.process(p))
        self.cap.errorOccurred.connect(lambda *_: self.info.setText("Gagal mengambil foto, coba lagi."))

    def refresh(self):
        self.stack.setCurrentIndex(0)

    def showEvent(self, e):
        if self.cam:
            self.cam.start()
        super().showEvent(e)

    def hideEvent(self, e):
        self.stop_camera()
        super().hideEvent(e)

    def stop_camera(self):
        if self.cam:
            self.cam.stop()

    def capture(self):
        self.info.setText("Menganalisis... tahan sebentar 🔍")
        self.cap.captureToFile(os.path.join(tempfile.gettempdir(), "skincek_tmp.jpg"))

    def upload(self):
        p, _ = QFileDialog.getOpenFileName(self, "Pilih foto wajah", "", "Gambar (*.jpg *.jpeg *.png)")
        if p:
            self.process(p)

    def process(self, path):
        answers = [c.currentIndex() for c in self.combos]
        try:
            r = analyzer.analyze(path, answers)
            dest = os.path.join(CAPDIR, time.strftime("scan_%Y%m%d_%H%M%S.jpg"))
            shutil.copy(path, dest)
            db.save_scan(self.shell.user["id"], r, dest)
            prods = db.products(r["tag"])[:3]
        except db.Error as e:
            return db_error(self, e)
        except Exception as e:
            return QMessageBox.warning(self, "Scan", f"Foto tidak bisa dianalisis: {e}")
        self.show_result(r, prods)

    def show_result(self, r, prods):
        while self.rl.count():
            w = self.rl.takeAt(0).widget()
            if w:
                w.deleteLater()
        self.rl.addWidget(title("Hasil Scan 🎀"))
        t = QLabel(f"Tipe kulit: <b style='color:#ff5fa2'>{r['type']}</b> &nbsp;|&nbsp; Skor: <b>{r['score']}</b>/100")
        t.setStyleSheet("font-size:18px")
        self.rl.addWidget(t)
        box = QGroupBox("Indikator")
        bl = QGridLayout(box)
        for i, (n, k) in enumerate([("Hidrasi", "hydration"), ("Kontrol minyak", "oil"),
                                    ("Bebas jerawat", "acne"), ("Kecerahan", "glow")]):
            bar = QProgressBar()
            bar.setValue(r[k])
            bl.addWidget(QLabel(f"{n} ({r[k]}%)"), i, 0)
            bl.addWidget(bar, i, 1)
        self.rl.addWidget(box)
        pb = QGroupBox("Rekomendasi untukmu")
        pl = QVBoxLayout(pb)
        for p in prods:
            pl.addWidget(QLabel(f"🧴 {p['name']} — {p['category']} — {rupiah(p['price'])}"))
        if not prods:
            pl.addWidget(QLabel("Belum ada rekomendasi."))
        self.rl.addWidget(pb)
        d = QLabel("⚠️ Hasil ini estimasi kasar, bukan diagnosis medis. Konsultasikan ke dokter kulit untuk masalah serius.")
        d.setWordWrap(True)
        d.setStyleSheet("color:#9a6b82;font-size:12px")
        self.rl.addWidget(d)
        b = QPushButton("Scan Ulang")
        b.setObjectName("ghost")
        b.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.rl.addWidget(b, alignment=Qt.AlignLeft)
        self.rl.addStretch()
        self.stack.setCurrentIndex(1)


# ---------------------------------------------------------------- Rutinitas
ROUTINE = {"pagi": ["Cuci muka", "Toner", "Serum vitamin C", "Moisturizer", "Sunscreen"],
           "malam": ["Hapus makeup", "Cuci muka", "Toner", "Serum", "Night cream"]}


class RoutinePage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell, self.boxes = shell, []
        l = QVBoxLayout(self)
        l.addWidget(title("Rutinitas Harian"))
        self.prog = QProgressBar()
        self.prog.setRange(0, 10)
        l.addWidget(self.prog)
        row = QHBoxLayout()
        for period, steps in ROUTINE.items():
            g = QGroupBox("🌤️ Pagi" if period == "pagi" else "🌙 Malam")
            gl = QVBoxLayout(g)
            for s in steps:
                cb = QCheckBox(s)
                cb.toggled.connect(lambda on, s=s, p=period: self.toggle(s, p, on))
                gl.addWidget(cb)
                self.boxes.append((period, s, cb))
            row.addWidget(g)
        l.addLayout(row)
        self.msg = QLabel("")
        self.msg.setStyleSheet("color:#35c48a;font-weight:600")
        l.addWidget(self.msg)
        l.addStretch()

    def toggle(self, s, p, on):
        try:
            db.routine_set(self.shell.user["id"], s, p, on)
        except db.Error as e:
            return db_error(self, e)
        self.update_prog()

    def update_prog(self):
        n = sum(cb.isChecked() for _, _, cb in self.boxes)
        self.prog.setValue(n)
        self.msg.setText("🎉 Hebat! Semua rutinitas hari ini selesai." if n == 10 else f"{n}/10 langkah selesai")

    def refresh(self):
        try:
            done = db.routine_done(self.shell.user["id"])
        except db.Error as e:
            return db_error(self, e)
        for p, s, cb in self.boxes:
            cb.blockSignals(True)
            cb.setChecked((p, s) in done)
            cb.blockSignals(False)
        self.update_prog()


# ---------------------------------------------------------------- Produk
class ProductPage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell = shell
        l = QVBoxLayout(self)
        l.addWidget(title("Produk Pilihan"))
        self.f = QComboBox()
        self.f.addItems(["Semua", "Kering", "Normal", "Berminyak", "Jerawat"])
        self.f.currentTextChanged.connect(self.load)
        l.addWidget(self.f)
        self.ls = QListWidget()
        l.addWidget(self.ls)

    def load(self, tag="Semua"):
        try:
            rows = db.products(tag)
        except db.Error as e:
            return db_error(self, e)
        self.ls.clear()
        for p in rows:
            self.ls.addItem(f"🧴  {p['name']}   •   {p['category']}   •   {rupiah(p['price'])}")

    def refresh(self):
        self.load(self.f.currentText())


# ---------------------------------------------------------------- Riwayat
class BarChart(QWidget):
    def __init__(self):
        super().__init__()
        self.data = []
        self.setMinimumHeight(190)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#ffffff"))
        if not self.data:
            p.setPen(QColor("#9a6b82"))
            p.drawText(self.rect(), Qt.AlignCenter, "Belum ada data scan")
            return
        n, w, h = len(self.data), self.width(), self.height()
        bw = min(60, (w - 40) / n - 10)
        for i, (lbl, s) in enumerate(self.data):
            x = 20 + i * ((w - 40) / n) + ((w - 40) / n - bw) / 2
            bh = (h - 50) * s / 100
            p.setBrush(QColor("#ff5fa2"))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(int(x), int(h - 28 - bh), int(bw), int(bh), 8, 8)
            p.setPen(QColor("#4a1d36"))
            p.drawText(int(x), int(h - 32 - bh), int(bw), 16, Qt.AlignCenter, str(s))
            p.drawText(int(x - 10), h - 24, int(bw + 20), 18, Qt.AlignCenter, lbl)


class HistoryPage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell = shell
        l = QVBoxLayout(self)
        l.addWidget(title("Riwayat Scan"))
        self.chart = BarChart()
        l.addWidget(self.chart)
        self.ls = QListWidget()
        l.addWidget(self.ls, 1)

    def refresh(self):
        try:
            h = db.history(self.shell.user["id"])
        except db.Error as e:
            return db_error(self, e)
        self.chart.data = [(r["scanned_at"].strftime("%d/%m"), r["score"]) for r in h[-8:]]
        self.chart.update()
        self.ls.clear()
        for r in reversed(h):
            self.ls.addItem(f"{r['scanned_at']:%d %b %Y %H:%M}   •   {r['skin_type']}   •   Skor {r['score']}")


# ---------------------------------------------------------------- Profil
class ProfilePage(QWidget):
    def __init__(self, shell):
        super().__init__()
        self.shell = shell
        l = QVBoxLayout(self)
        l.addWidget(title("Profil"))
        l.addWidget(mascot(100))
        self.n = QLabel()
        self.n.setStyleSheet("font-size:22px;font-weight:700")
        self.e = QLabel()
        self.t = QLabel()
        for w in (self.n, self.e, self.t):
            l.addWidget(w)
        b = QPushButton("🚪 Keluar Akun")
        b.setObjectName("ghost")
        b.clicked.connect(shell.ask_logout)
        l.addWidget(b, alignment=Qt.AlignLeft)
        l.addStretch()

    def refresh(self):
        u = self.shell.user
        self.n.setText(u["name"])
        self.e.setText(u["email"])
        try:
            h = db.history(u["id"])
            self.t.setText("Tipe kulit: " + (h[-1]["skin_type"] if h else "belum di-scan"))
        except db.Error:
            self.t.setText("")


# ---------------------------------------------------------------- Shell
class AppShell(QWidget):
    NAV = ["🏠 Beranda", "📷 Scan Kulit", "✅ Rutinitas", "🛍️ Produk", "📈 Riwayat", "👤 Profil"]

    def __init__(self, user, on_logout):
        super().__init__()
        self.user, self.on_logout = user, on_logout
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        side = QWidget()
        side.setObjectName("side")
        side.setFixedWidth(210)
        sl = QVBoxLayout(side)
        sl.addWidget(title("🌸 SkinCek", 22))
        self.pages = [HomePage(self), ScanPage(self), RoutinePage(self),
                      ProductPage(self), HistoryPage(self), ProfilePage(self)]
        self.stack = QStackedWidget()
        grp = QButtonGroup(self)
        for i, (t, p) in enumerate(zip(self.NAV, self.pages)):
            b = QPushButton(t)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.clicked.connect(lambda _, i=i: self.go(i))
            grp.addButton(b)
            sl.addWidget(b)
            self.stack.addWidget(p)
            if i == 0:
                b.setChecked(True)
        self.btns = grp.buttons()
        sl.addStretch()
        out = QPushButton("🚪 Keluar")
        out.setObjectName("nav")
        out.clicked.connect(self.ask_logout)
        sl.addWidget(out)
        root.addWidget(side)
        root.addWidget(self.stack, 1)
        self.go(0)

    def go(self, i):
        self.btns[i].setChecked(True)
        self.stack.setCurrentIndex(i)
        self.pages[i].refresh()

    def ask_logout(self):
        m = QMessageBox(self)
        m.setWindowTitle("Keluar")
        m.setText(f"Yakin mau keluar, {self.user['name']}?\nSampai jumpa lagi, jangan lupa sunscreen ☀️")
        m.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
        m.button(QMessageBox.Yes).setText("Keluar")
        m.button(QMessageBox.Cancel).setText("Batal")
        if m.exec() == QMessageBox.Yes:
            self.pages[1].stop_camera()
            self.on_logout()


class Root(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SkinCek")
        self.resize(1100, 700)
        self.splash = Splash()
        self.login = LoginPage(self.enter)
        self.addWidget(self.splash)
        self.addWidget(self.login)
        self.shell = None
        self.splash.start(lambda: self.setCurrentWidget(self.login))

    def enter(self, user):
        self.shell = AppShell(user, self.leave)
        self.addWidget(self.shell)
        self.setCurrentWidget(self.shell)

    def leave(self):
        self.setCurrentWidget(self.login)
        self.removeWidget(self.shell)
        self.shell.deleteLater()
        self.shell = None

    def closeEvent(self, e):
        if self.shell:
            self.shell.pages[1].stop_camera()
        super().closeEvent(e)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)
    w = Root()
    w.show()
    sys.exit(app.exec())
