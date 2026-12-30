import sys
from PySide6.QtCore import QTimer, QEventLoop
from PySide6.QtWidgets import QToolButton, QMenu
from db import Database
from pages import *

BIRU_LATAR = (
    "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
    "stop:0 #F7FBFF,stop:1 #DCEEFF)"
)


class Login(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Login - Rezky Laundry")
        self.resize(900, 550)
        self.setMinimumSize(800, 500)
        self.setObjectName("login")

        self.setStyleSheet(f"""
            QDialog#login {{ background: {BIRU_LATAR}; }}
            QLabel {{ color:#10316B; background:transparent; }}
            QFrame#loginCard {{ background:white; border-radius:24px; }}
            QLineEdit {{
                background:#F4F9FF; border:1px solid #BCDDF7;
                border-radius:10px; padding:0 14px; min-height:44px;
                font-size:14px; color:#10316B;
            }}
            QLineEdit:focus {{ border:2px solid #1687ED; }}
            QCheckBox {{ color:#10316B; }}
            QPushButton {{
                background:#1275E0; color:white; border:none;
                border-radius:10px; min-height:44px; font-weight:bold;
            }}
            QPushButton:hover {{ background:#0B62C4; }}
            QPushButton#link {{
                background:transparent; color:#1769B3; min-height:28px;
            }}
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(25)

        # KIRI: SAPAAN DAN MASKOT
        left = QVBoxLayout()
        left.setAlignment(Qt.AlignCenter)

        ajakan = QLabel("Let's\nLogin!")
        ajakan.setAlignment(Qt.AlignCenter)
        ajakan.setStyleSheet(
            "font-size:34px;font-weight:bold;color:#10316B;"
        )
        left.addWidget(ajakan)
        left.addWidget(picture("maskot.png", 300, "🦦"))

        # KANAN: FORM
        card = QFrame()
        card.setObjectName("loginCard")
        card.setFixedWidth(390)

        form = QVBoxLayout(card)
        form.setContentsMargins(35, 30, 35, 25)
        form.setSpacing(12)

        title = QLabel("Welcome Back!")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:28px;font-weight:bold;")

        description = QLabel("Masuk untuk melanjutkan")
        description.setAlignment(Qt.AlignCenter)

        self.user = QLineEdit()
        self.user.setPlaceholderText("👤  Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("🔒  Password")
        self.password.setEchoMode(QLineEdit.Password)

        show = QCheckBox("Tampilkan Password")
        show.toggled.connect(
            lambda on: self.password.setEchoMode(
                QLineEdit.Normal if on else QLineEdit.Password
            )
        )

        login_btn = button("Login", self.check)
        login_btn.setDefault(True)

        register_btn = QPushButton("Belum punya akun? Daftar")
        register_btn.setObjectName("link")
        register_btn.setAutoDefault(False)
        register_btn.clicked.connect(self.register)

        google_btn = QPushButton("Masuk dengan Google")
        google_btn.setObjectName("link")
        google_btn.setAutoDefault(False)
        google_btn.clicked.connect(self.google_login)

        merek = QLabel("👕 Rezky Laundry")
        merek.setAlignment(Qt.AlignCenter)
        merek.setStyleSheet("font-weight:bold;")

        form.addStretch()
        for widget in (
            title, description, self.user, self.password,
            show, login_btn, register_btn, google_btn
        ):
            form.addWidget(widget)
        form.addStretch()
        form.addWidget(merek)

        main_layout.addLayout(left, 1)
        main_layout.addWidget(card)

    def check(self):
        if not self.db.login(
            self.user.text().strip(),
            self.password.text()
        ):
            raise ValueError("Username atau password salah.")
        self.accept()

    def register(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Daftar Akun - Rezky Laundry")
        dialog.resize(420, 400)

        layout = QVBoxLayout(dialog)

        title = QLabel("Buat Akun Baru")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:24px;font-weight:bold;")

        username = QLineEdit()
        username.setPlaceholderText("Buat Username")

        password = QLineEdit()
        password.setPlaceholderText("Buat Password")
        password.setEchoMode(QLineEdit.Password)

        confirm = QLineEdit()
        confirm.setPlaceholderText("Konfirmasi Password")
        confirm.setEchoMode(QLineEdit.Password)

        def warn(pesan):
            QMessageBox.warning(dialog, "Peringatan", pesan)

        def save_account():
            user = username.text().strip()
            pwd = password.text()

            if not user or not pwd:
                warn("Username dan password wajib diisi.")
                return

            if len(pwd) < 8:
                warn("Password minimal 8 karakter.")
                return

            if pwd != confirm.text():
                warn("Konfirmasi password tidak cocok.")
                return

            try:
                existing = self.db.query(
                    "SELECT id FROM pengguna WHERE username=?",
                    (user,)
                )

                if existing:
                    warn("Username sudah digunakan.")
                    return

                self.db.set_password(user, pwd)

                QMessageBox.information(
                    dialog, "Berhasil",
                    "Akun berhasil dibuat! Silakan login."
                )
                dialog.accept()

            except Exception as e:
                QMessageBox.critical(
                    dialog, "Database Error", str(e)
                )

        for widget in (title, username, password, confirm):
            layout.addWidget(widget)

        save_btn = QPushButton("Daftar Sekarang")
        save_btn.clicked.connect(save_account)
        layout.addWidget(save_btn)

        dialog.exec()

    def google_login(self):
        QMessageBox.information(
            self, "Login Google",
            "Autentikasi Google belum dihubungkan."
        )


class Main(QMainWindow):
    def __init__(self, db, user):
        super().__init__()

        self.db = db
        self.logged_out = False
        self.loop = None

        self.setWindowTitle("Rezky Laundry")
        self.resize(1400, 850)
        self.setMinimumSize(1100, 700)

        root = QWidget()
        root.setObjectName("root")
        root.setStyleSheet(f"QWidget#root{{background:{BIRU_LATAR};}}")

        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 12, 0)
        outer.setSpacing(12)

        # SIDEBAR
        side = QFrame()
        side.setObjectName("side")
        side.setFixedWidth(220)
        side.setStyleSheet("""
            QFrame#side {
                background:qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #1565C0,stop:1 #0D47A1);
                border-radius:0;
            }
            QFrame#side QPushButton {
                background:transparent; color:white; border:none;
                border-radius:10px; text-align:left;
                padding:0 14px; min-height:42px;
                font-size:14px; font-weight:bold;
            }
            QFrame#side QPushButton:hover {
                background:rgba(255,255,255,40);
            }
            QFrame#side QPushButton:checked {
                background:#55ACF5; color:white;
            }
        """)

        menu = QVBoxLayout(side)
        menu.setContentsMargins(12, 14, 12, 14)
        menu.setSpacing(6)

        kotak_logo = QFrame()
        kotak_logo.setStyleSheet(
            "background:white;border-radius:16px;"
        )
        isi_logo = QVBoxLayout(kotak_logo)
        isi_logo.addWidget(picture("logo.svg", 150, "REZKY LAUNDRY"))
        menu.addWidget(kotak_logo)
        menu.addSpacing(10)

        # HALAMAN
        self.stack = QStackedWidget()

        self.header = QLabel()
        self.header.setStyleSheet(
            "font-size:24px;font-weight:bold;color:#10316B;"
        )

        self.notice = QLabel()
        self.notice.setStyleSheet("color:#10316B;font-weight:bold;")

        self.menu_buttons = []

        pages = [
            (Dashboard, "🏠   Dashboard"),
            (Customers, "👤   Pelanggan"),
            (Services, "🧺   Layanan"),
            (Cashier, "🛒   Transaksi"),
            (Payments, "💳   Pembayaran"),
            (StatusPage, "🔄   Status Laundry"),
            (History, "🕒   Riwayat"),
            (Report, "📊   Laporan"),
            (Settings, "⚙️   Pengaturan")
        ]

        for cls, teks in pages:
            page = cls(db)
            self.stack.addWidget(page)

            btn = QPushButton(teks)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(
                lambda checked=False, p=page:
                safely(self, lambda: self.open(p))
            )

            menu.addWidget(btn)
            self.menu_buttons.append(btn)

        menu.addStretch()

        logout_btn = QPushButton("🚪   Logout")
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.clicked.connect(self.logout)
        menu.addWidget(logout_btn)

        # HEADER
        right = QVBoxLayout()
        right.setContentsMargins(0, 10, 0, 8)
        right.setSpacing(8)

        akun = QToolButton()
        akun.setText(f"👤 {user.title()}  ▾")
        akun.setPopupMode(QToolButton.InstantPopup)
        akun.setStyleSheet(
            "QToolButton{background:white;color:#10316B;"
            "border:1px solid #D6E9FA;border-radius:10px;"
            "padding:8px 14px;font-weight:bold;}"
            "QToolButton::menu-indicator{image:none;}"
        )
        pilihan = QMenu(akun)
        pilihan.addAction("Pengaturan", lambda: self.navigate(8))
        pilihan.addAction("Logout", self.logout)
        akun.setMenu(pilihan)

        header_layout = QHBoxLayout()
        header_layout.addWidget(self.header)
        header_layout.addStretch()
        header_layout.addWidget(self.notice)
        header_layout.addSpacing(20)
        header_layout.addWidget(akun)

        right.addLayout(header_layout)
        right.addWidget(self.stack)

        outer.addWidget(side)
        outer.addLayout(right, 1)
        self.setCentralWidget(root)

        # HUBUNGKAN TOMBOL DASHBOARD
        dashboard = self.stack.widget(0)
        dashboard.hello.setText(f"Halo, {user.title()}! 👋")

        for tombol, nomor in (
            (dashboard.customer_button, 1),
            (dashboard.transaction_button, 3),
            (dashboard.status_button, 5),
            (dashboard.history_button, 6)
        ):
            tombol.clicked.connect(
                lambda checked=False, i=nomor: self.navigate(i)
            )

        self.navigate(0)

    def navigate(self, index):
        page = self.stack.widget(index)
        safely(self, lambda: self.open(page))

    def open(self, page):
        self.stack.setCurrentWidget(page)

        index = self.stack.indexOf(page)
        if index >= 0:
            self.menu_buttons[index].setChecked(True)

        # Judul di header hanya untuk halaman tanpa judul sendiri
        self.header.setText(
            page.title if isinstance(page, (Cashier, StatusPage))
            else ""
        )

        page.refresh()

        result = self.db.query(
            "SELECT COUNT(*) FROM transaksi WHERE status='Selesai'"
        )
        count = result[0][0] if result else 0
        self.notice.setText(f"🔔 {count} cucian siap diambil")

    def logout(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Konfirmasi Logout")
        dialog.setFixedSize(420, 220)
        dialog.setStyleSheet(
            "QDialog{background:white;}"
            "QLabel{color:#10316B;background:transparent;}"
            "QPushButton{border:none;border-radius:10px;"
            "min-height:40px;font-weight:bold;}"
        )

        susun = QHBoxLayout(dialog)
        susun.addWidget(picture("maskot.png", 140, "🦦"))

        kanan = QVBoxLayout()
        tanya = QLabel("Apakah Anda yakin\ningin keluar dari aplikasi?")
        tanya.setAlignment(Qt.AlignCenter)
        tanya.setStyleSheet("font-size:15px;font-weight:bold;")

        batal = QPushButton("Batal")
        batal.setStyleSheet("background:#E3F1FF;color:#10316B;")
        batal.clicked.connect(dialog.reject)

        keluar = QPushButton("Logout")
        keluar.setStyleSheet("background:#EF4458;color:white;")
        keluar.clicked.connect(dialog.accept)

        tombol = QHBoxLayout()
        tombol.addWidget(batal)
        tombol.addWidget(keluar)

        kanan.addStretch()
        kanan.addWidget(tanya)
        kanan.addSpacing(15)
        kanan.addLayout(tombol)
        kanan.addStretch()
        susun.addLayout(kanan, 1)

        if dialog.exec() == QDialog.Accepted:
            self.logged_out = True
            self.close()

    def closeEvent(self, event):
        super().closeEvent(event)

        if self.loop is not None:
            self.loop.quit()


def splash():
    import os
    import time
    from PySide6.QtCore import Qt, QRect
    from PySide6.QtGui import QPixmap, QPainter, QColor, QFont
    from PySide6.QtWidgets import QApplication, QSplashScreen

    dasar = QPixmap(760, 420)
    dasar.fill(QColor("#E8F4FF"))

    p = QPainter(dasar)

    folder = os.path.dirname(os.path.abspath(__file__))
    lokasi = os.path.join(folder, "assets", "maskot.png")

    maskot = QPixmap(lokasi)
    if not maskot.isNull():
        p.drawPixmap(QRect(418, 45, 340, 350), maskot)

    def tulis(y, tinggi, teks, ukuran, warna):
        font = QFont("Arial Rounded MT Bold")
        font.setPixelSize(ukuran)
        p.setFont(font)
        p.setPen(QColor(warna))
        p.drawText(QRect(20, y, 440, tinggi), Qt.AlignCenter, teks)

    tulis(60, 150, "Rezky\nLaundry", 60, "#1668D6")
    tulis(230, 30, "Welcome to Rezky Laundry", 23, "#10316B")
    tulis(265, 24, "Laundry Management System", 15, "#3F5F8F")
    p.end()

    layar = QSplashScreen(dasar)
    layar.show()

    for nilai in range(101):
        gambar = QPixmap(dasar)
        p = QPainter(gambar)
        p.fillRect(80, 320, 320, 16, QColor("#C9DFF7"))
        p.fillRect(80, 320, int(3.2 * nilai), 16, QColor("#1E90F0"))
        tulis(345, 24, f"Loading... {nilai}%", 14, "#10316B")
        p.end()
        layar.setPixmap(gambar)
        QApplication.processEvents()
        time.sleep(0.03)

    layar.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    app.setQuitOnLastWindowClosed(False)
    splash()
    try:
        db = Database()
    except Exception as e:
        QMessageBox.critical(
            None, "Database",
                       f"Gagal membuka database lokal.\n{e}"
        )
        sys.exit(1)
    while True:
        login = Login(db)
        if not login.exec():
            break
        window = Main(db, login.user.text())
        window.loop = QEventLoop()
        window.show()
        window.loop.exec()
        if not window.logged_out:
            break