"""Mengambil screenshot setiap halaman aplikasi (mode offscreen) untuk dokumen rancangan UI/UX."""
import os, sys, datetime
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["SKINCEK_DB"] = "/tmp/shot.db"
os.environ["SKINCEK_ENGINE"] = "sqlite"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.path.exists("/tmp/shot.db"):
    os.remove("/tmp/shot.db")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from PySide6.QtTest import QTest
import main, ui
from database import Database
from models import User, AnalisisService, Checkin, Analisis, Produk
from widgets import resource_path

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "img", "raw")
app = QApplication(sys.argv)
app.setStyleSheet(ui.QSS)
db = Database()


def shot(widget, name, wait=1300):
    QTest.qWait(wait)
    widget.grab().save(f"{OUT}/{name}.png")
    print("ok", name)


# data demo
admin, siti = User.authenticate("admin", "admin123"), User.authenticate("siti", "siti123")
for jw, ms, note in [(["Berminyak", "Kombinasi", "Berminyak", None], [1, 2], "Sering jerawat di dagu"),
                     (["Kering", "Kering", "Normal", None], [3, 6], "Musim kemarau"),
                     (["Kombinasi", "Normal", "Kombinasi", None], [2, 3], ""),
                     (["Kombinasi", "Normal", "Kombinasi", None], [1], "Rutin pakai sunscreen"),
                     (["Kombinasi", "Normal", "Kombinasi", None], [], "Kulit lagi bagus 🎉"),
                     (["Kombinasi", "Normal", "Kombinasi", None], [4], "")]:
    AnalisisService.proses(siti.id, jw, ms, note)
for k in range(1, 4):
    for rid in (1, 2, 3):
        db.execute("INSERT INTO trx_checkin(user_id,rutinitas_id,tanggal) VALUES(?,?,?)",
                   (admin.id, rid, (datetime.date.today() - datetime.timedelta(days=k)).isoformat()))
for rid in (1, 2, 3, 4, 5):
    Checkin.toggle(admin.id, rid, True)

sp = main.SplashWindow(); sp.show(); sp.anim.start(); shot(sp, "01_splash", 1100); sp.close()
lw = main.LoginWindow(); lw.show(); shot(lw, "02_login")
lw.stack.setCurrentIndex(1); shot(lw, "03_register", 400); lw.close()

w = main.MainWindow(admin); w.show()
pages = [("dash", "04_dashboard"), ("cek", "05_cek_kulit"), ("rutin", "07_rutinitas"), ("riwayat", "08_riwayat"),
         ("produk", "09_produk"), ("jenis", "11_jenis_kulit"), ("masalah", "12_masalah"),
         ("rutin_m", "13_langkah_rutinitas"), ("user", "14_pengguna")]
for key, name in pages:
    w.show_page(key)
    if key == "cek":
        w.resize(1180, 1080)
        pg = w.pages["cek"]
        for gi, (g, _) in enumerate(pg.groups):
            g.buttons()[3 if gi in (0, 2) else 1 if gi == 1 else 0].setChecked(True) if gi < 3 else g.buttons()[1].setChecked(True)
        pg.checks[0][0].setChecked(True); pg.checks[1][0].setChecked(True)
        shot(w, name); w.resize(1180, 780)
        continue
    shot(w, name)
    if key == "produk":
        d = ui.FormDialog(w, "Tambah Data", w.pages["produk"].fields); d.show(); shot(d, "10_form_produk", 300); d.close()

rows = Analisis.rows()
a = Analisis.find(rows[0]["id"])
d = ui.ResultDialog(w, a, rows[0]["jenis_kulit"]); d.show(); shot(d, "06_hasil", 1700); d.close()

w.close()
fw = main.FarewellWindow("Siti Aulia"); fw.show(); shot(fw, "15_logout", 900); fw.close()
print("selesai")
