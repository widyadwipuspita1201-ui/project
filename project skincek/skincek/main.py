"""SkinCek - Aplikasi Cek Kulit & Rekomendasi Skincare (PySide6 + OOP)."""
import sys
from PySide6.QtCore import Qt, Signal, QTimer, QVariantAnimation, QEasingCurve
from PySide6.QtGui import QIcon, QColor
from PySide6.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QLineEdit,
                               QFrame, QStackedWidget, QButtonGroup, QMessageBox, QProgressBar)

from database import Database
from models import User
from ui import (QSS, card, msg_error, DashboardPage, CekKulitPage, RiwayatPage, RutinitasPage, make_master_pages)
from widgets import Mascot, fade_in, HeartsFrame, LottieWidget, resource_path


class SplashWindow(QWidget):
    """Layar pembuka: logo, maskot, Lottie, dan bilah loading animasi."""
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setObjectName("root")
        self.setFixedSize(560, 420)
        self.setWindowTitle("SkinCek")
        f = HeartsFrame(QColor(255, 126, 182, 90))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(f)
        v = QVBoxLayout(f)
        v.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(Mascot(170))
        row.addWidget(LottieWidget("assets/heart.json", 90))
        row.addStretch()
        v.addLayout(row)
        t = QLabel("SkinCek")
        t.setAlignment(Qt.AlignCenter)
        t.setStyleSheet("font-size:44px;font-weight:900;color:#E8559A;")
        s = QLabel("Kenali kulitmu, rawat dengan penuh cinta 💖")
        s.setAlignment(Qt.AlignCenter)
        self.bar = QProgressBar()
        self.bar.setFixedWidth(300)
        self.bar.setFormat("Memuat…")
        v.addWidget(t)
        v.addWidget(s)
        v.addWidget(self.bar, 0, Qt.AlignCenter)
        v.addStretch()
        self.anim = QVariantAnimation(self)
        self.anim.setStartValue(0)
        self.anim.setEndValue(100)
        self.anim.setDuration(2200)
        self.anim.setEasingCurve(QEasingCurve.InOutSine)
        self.anim.valueChanged.connect(lambda x: self.bar.setValue(int(x)))
        self.anim.finished.connect(self.finished.emit)

    def start(self):
        self.show()
        self.anim.start()


class FarewellWindow(QWidget):
    """Halaman perpisahan setelah logout."""
    finished = Signal()

    def __init__(self, nama):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setObjectName("root")
        self.setFixedSize(560, 420)
        f = HeartsFrame(QColor(255, 126, 182, 90))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(f)
        v = QVBoxLayout(f)
        v.addStretch()
        v.addWidget(Mascot(190, "wink"), 0, Qt.AlignCenter)
        t = QLabel(f"Sampai jumpa, {nama.split()[0]}! 👋")
        t.setAlignment(Qt.AlignCenter)
        t.setStyleSheet("font-size:28px;font-weight:900;color:#E8559A;")
        s = QLabel("Jangan lupa pakai sunscreen & minum air putih ya 💧💖")
        s.setAlignment(Qt.AlignCenter)
        v.addWidget(t)
        v.addWidget(s)
        v.addStretch()

    def start(self, ms=2200):
        self.show()
        QTimer.singleShot(ms, self._done)

    def _done(self):
        self.close()
        self.finished.emit()


class LoginWindow(QWidget):
    logged_in = Signal(object)

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("SkinCek — Masuk")
        self.resize(980, 600)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        left = HeartsFrame()
        left.setObjectName("sidebar")
        lv = QVBoxLayout(left)
        lv.addStretch()
        lv.addWidget(Mascot(260), 0, Qt.AlignCenter)
        logo = QLabel("SkinCek")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size:46px;font-weight:900;color:#FFFFFF;")
        tag = QLabel("Kenali kulitmu, rawat dengan penuh cinta 💖")
        tag.setAlignment(Qt.AlignCenter)
        tag.setStyleSheet("font-size:15px;")
        lv.addWidget(logo)
        lv.addWidget(tag)
        lv.addStretch()
        lay.addWidget(left, 5)
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(70, 40, 70, 40)
        rv.addStretch()
        self.stack = QStackedWidget()
        self.stack.addWidget(self._login_form())
        self.stack.addWidget(self._register_form())
        rv.addWidget(self.stack)
        rv.addStretch()
        lay.addWidget(right, 5)

    def _title(self, t, s):
        a = QLabel(t)
        a.setObjectName("title")
        b = QLabel(s)
        b.setObjectName("sub")
        return a, b

    def _login_form(self):
        w = QWidget()
        v = QVBoxLayout(w)
        for x in self._title("Selamat datang! 👋", "Masuk untuk mulai cek kulit."):
            v.addWidget(x)
        self.u = QLineEdit()
        self.u.setPlaceholderText("Username")
        self.p = QLineEdit()
        self.p.setPlaceholderText("Password")
        self.p.setEchoMode(QLineEdit.Password)
        self.p.returnPressed.connect(self.do_login)
        b = QPushButton("Masuk")
        b.clicked.connect(self.do_login)
        r = QPushButton("Belum punya akun? Daftar")
        r.setObjectName("ghost")
        r.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        hint = QLabel("Demo: admin / admin123  •  siti / siti123\nDatabase: " + Database().info)
        hint.setObjectName("sub")
        for x in (self.u, self.p, b, r, hint):
            v.addWidget(x)
        return w

    def _register_form(self):
        w = QWidget()
        v = QVBoxLayout(w)
        for x in self._title("Buat akun baru 🌱", "Gratis dan cepat."):
            v.addWidget(x)
        self.ru, self.rn, self.rp = QLineEdit(), QLineEdit(), QLineEdit()
        self.ru.setPlaceholderText("Username")
        self.rn.setPlaceholderText("Nama lengkap")
        self.rp.setPlaceholderText("Password (min. 6 karakter)")
        self.rp.setEchoMode(QLineEdit.Password)
        b = QPushButton("Daftar")
        b.clicked.connect(self.do_register)
        back = QPushButton("← Kembali ke login")
        back.setObjectName("ghost")
        back.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        for x in (self.ru, self.rn, self.rp, b, back):
            v.addWidget(x)
        return w

    def do_login(self):
        user = User.authenticate(self.u.text(), self.p.text())
        if not user:
            msg_error(self, "Username atau password salah.")
            return
        self.p.clear()
        self.logged_in.emit(user)

    def do_register(self):
        try:
            User.register(self.ru.text(), self.rn.text(), self.rp.text())
        except ValueError as e:
            msg_error(self, str(e))
            return
        QMessageBox.information(self, "Berhasil", "Akun dibuat! Silakan masuk.")
        self.stack.setCurrentIndex(0)


class MainWindow(QWidget):
    logout = Signal()

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setObjectName("root")
        self.setWindowTitle(f"SkinCek — {user.nama}")
        self.resize(1180, 780)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(240)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(16, 20, 16, 20)
        logo = QLabel("💧 SkinCek")
        logo.setStyleSheet("font-size:26px;font-weight:900;color:#FFFFFF;")
        sv.addWidget(logo)
        who = QLabel(f"{user.nama}\n({user.role})")
        sv.addWidget(who)
        sv.addSpacing(10)
        self.stack = QStackedWidget()
        self.pages, self.group = {}, QButtonGroup(self)
        self.group.setExclusive(True)

        self._add(sv, "dash", "🏠  Dashboard", DashboardPage(user, lambda: self.show_page("cek")))
        self._add(sv, "cek", "🧴  Cek Kulit", CekKulitPage(user))
        self._add(sv, "rutin", "🌸  Rutinitas", RutinitasPage(user))
        self._add(sv, "riwayat", "📋  Riwayat", RiwayatPage(user, lambda: self.show_page("cek")))
        self.pages["cek"].done.connect(lambda: self.show_page("riwayat"))
        masters = make_master_pages(user.is_admin)
        self._add(sv, "produk", "🛍  Produk", masters["produk"])
        if user.is_admin:
            sv.addSpacing(8)
            sv.addWidget(QLabel("MASTER DATA"))
            self._add(sv, "jenis", "🧬  Jenis Kulit", masters["jenis"])
            self._add(sv, "masalah", "🎯  Masalah Kulit", masters["masalah"])
            self._add(sv, "rutin_m", "🗓  Langkah Rutinitas", masters["rutin"])
            self._add(sv, "user", "👥  Pengguna", masters["user"])
        sv.addStretch()
        out = QPushButton("⎋  Logout")
        out.setObjectName("danger")
        out.clicked.connect(self.do_logout)
        sv.addWidget(out)
        lay.addWidget(side)
        lay.addWidget(self.stack, 1)
        self.show_page("dash")

    def _add(self, layout, key, text, page):
        b = QPushButton(text)
        b.setObjectName("nav")
        b.setCheckable(True)
        b.clicked.connect(lambda: self.show_page(key))
        self.group.addButton(b)
        layout.addWidget(b)
        self.pages[key] = page
        self.stack.addWidget(page)
        page._btn = b

    def show_page(self, key):
        page = self.pages[key]
        page._btn.setChecked(True)
        self.stack.setCurrentWidget(page)
        page.refresh()
        fade_in(page)

    def do_logout(self):
        if QMessageBox.question(self, "Logout", "Yakin ingin keluar?") == QMessageBox.Yes:
            self.logout.emit()


class App:
    """Controller aplikasi: Splash -> Login -> Main -> Logout (farewell) -> Login."""

    def __init__(self):
        self.qt = QApplication(sys.argv)
        self.qt.setStyleSheet(QSS)
        self.qt.setWindowIcon(QIcon(resource_path("assets/icon.ico")))
        Database()
        self.splash = SplashWindow()
        self.splash.finished.connect(self._after_splash)
        self.splash.start()

    def _after_splash(self):
        self.splash.close()
        self.show_login()

    def show_login(self):
        self.login = LoginWindow()
        self.login.logged_in.connect(self.show_main)
        self.login.show()

    def show_main(self, user):
        self.login.close()
        self.main = MainWindow(user)
        self.main.logout.connect(self._logout)
        self.main.show()

    def _logout(self):
        nama = self.main.user.nama
        self.main.close()
        self.bye = FarewellWindow(nama)
        self.bye.finished.connect(self.show_login)
        self.bye.start()

    def run(self):
        return self.qt.exec()


if __name__ == "__main__":
    sys.exit(App().run())
