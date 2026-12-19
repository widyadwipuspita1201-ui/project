"""Widget kustom & animasi: maskot 3D 'Tetes', cincin skor, fade transition, count-up."""
import math
from PySide6.QtCore import Qt, QVariantAnimation, QEasingCurve, QPropertyAnimation, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QPainterPath, QPen, QFont
from PySide6.QtWidgets import QWidget, QGraphicsOpacityEffect, QLabel

MINT, CORAL, CREAM, INK = "#FF7EB6", "#FF5C9A", "#FFF0F6", "#4A2040"


def fade_in(widget, ms=380):
    eff = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(eff)
    anim = QPropertyAnimation(eff, b"opacity", widget)
    anim.setDuration(ms)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.finished.connect(lambda: widget.setGraphicsEffect(None))
    anim.start()
    widget._fade = anim


def count_up(label: QLabel, target: int, suffix="", ms=900):
    anim = QVariantAnimation(label)
    anim.setStartValue(0)
    anim.setEndValue(int(target))
    anim.setDuration(ms)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.valueChanged.connect(lambda v: label.setText(f"{int(v)}{suffix}"))
    anim.start()
    label._count = anim


class Mascot(QWidget):
    """Maskot 3D 'Tetes' - tetesan air mint bertopi daun, pipi pink; dilukis dengan gradien radial + animasi memantul."""

    def __init__(self, size=220, pose="normal"):
        super().__init__()
        self.pose = pose  # normal | wink | wow
        self.setFixedSize(size, int(size * 1.1))
        self._t = 0.0
        self.anim = QVariantAnimation(self)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setDuration(1500)
        self.anim.setLoopCount(-1)
        self.anim.valueChanged.connect(self._tick)
        self.anim.start()

    def _tick(self, v):
        self._t = v
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        s = math.sin(self._t * math.pi)
        bounce = s * h * 0.07
        cx, top, bottom = w / 2, h * 0.14 - bounce, h * 0.86 - bounce
        # bayangan
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, int(55 - 25 * s)))
        sw = w * (0.46 - 0.10 * s)
        p.drawEllipse(QPointF(cx, h * 0.93), sw / 2, h * 0.028)
        # badan tetesan
        path = QPainterPath()
        path.moveTo(cx, top)
        path.cubicTo(cx + w * 0.08, top + h * 0.2, cx + w * 0.40, top + h * 0.30, cx + w * 0.40, top + h * 0.56)
        path.cubicTo(cx + w * 0.40, bottom + h * 0.02, cx - w * 0.40, bottom + h * 0.02, cx - w * 0.40, top + h * 0.56)
        path.cubicTo(cx - w * 0.40, top + h * 0.30, cx - w * 0.08, top + h * 0.2, cx, top)
        g = QRadialGradient(QPointF(cx - w * 0.14, top + h * 0.38), w * 0.62)
        g.setColorAt(0.0, QColor("#FFF0F7"))
        g.setColorAt(0.45, QColor("#FF8FC0"))
        g.setColorAt(1.0, QColor("#D9548F"))
        p.setBrush(g)
        p.drawPath(path)
        # kilau 3D
        p.setBrush(QColor(255, 255, 255, 150))
        p.drawEllipse(QPointF(cx - w * 0.19, top + h * 0.42), w * 0.05, h * 0.085)
        p.setBrush(QColor(255, 255, 255, 120))
        p.drawEllipse(QPointF(cx - w * 0.19, top + h * 0.55), w * 0.022, h * 0.025)
        # mata
        ey = top + h * 0.53
        for dx in (-0.14, 0.14):
            if self.pose == "wink" and dx > 0:  # mata kedip
                p.setPen(QPen(QColor(INK), max(2, w * 0.016), Qt.SolidLine, Qt.RoundCap))
                p.setBrush(Qt.NoBrush)
                arc = QPainterPath(QPointF(cx + w * dx - w * 0.04, ey + h * 0.005))
                arc.quadTo(QPointF(cx + w * dx, ey - h * 0.05), QPointF(cx + w * dx + w * 0.04, ey + h * 0.005))
                p.drawPath(arc)
                p.setPen(Qt.NoPen)
                continue
            p.setBrush(QColor(INK))
            p.drawEllipse(QPointF(cx + w * dx, ey), w * 0.045, h * 0.055)
            p.setBrush(Qt.white)
            p.drawEllipse(QPointF(cx + w * dx - w * 0.014, ey - h * 0.018), w * 0.016, h * 0.02)
        # pipi
        p.setBrush(QColor(255, 70, 140, 130))
        for dx in (-0.25, 0.25):
            p.drawEllipse(QPointF(cx + w * dx, ey + h * 0.07), w * 0.05, h * 0.03)
        # senyum / mulut 'wow'
        if self.pose == "wow":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(INK))
            p.drawEllipse(QPointF(cx, ey + h * 0.11), w * 0.05, h * 0.045)
            p.setBrush(QColor("#FF6FA5"))
            p.drawEllipse(QPointF(cx, ey + h * 0.125), w * 0.03, h * 0.02)
        pen = QPen(QColor(INK), max(2, w * 0.014), Qt.SolidLine, Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        if self.pose != "wow":
            sm = QPainterPath(QPointF(cx - w * 0.07, ey + h * 0.08))
            sm.quadTo(QPointF(cx, ey + h * 0.15), QPointF(cx + w * 0.07, ey + h * 0.08))
            p.drawPath(sm)
        # pita (bow) lavender
        p.setPen(Qt.NoPen)
        bx, by = cx + w * 0.17, top + h * 0.07
        bg = QRadialGradient(QPointF(bx, by), w * 0.18)
        bg.setColorAt(0, QColor("#E3D0FF"))
        bg.setColorAt(1, QColor("#A66CFF"))
        p.setBrush(bg)
        for sgn in (-1, 1):
            wing = QPainterPath(QPointF(bx, by))
            wing.cubicTo(bx + sgn * w * 0.06, by - h * 0.09, bx + sgn * w * 0.17, by - h * 0.07, bx + sgn * w * 0.16, by)
            wing.cubicTo(bx + sgn * w * 0.17, by + h * 0.07, bx + sgn * w * 0.06, by + h * 0.09, bx, by)
            p.drawPath(wing)
        p.setBrush(QColor("#8E55F0"))
        p.drawEllipse(QPointF(bx, by), w * 0.03, w * 0.03)


class ScoreRing(QWidget):
    def __init__(self, size=150):
        super().__init__()
        self.setFixedSize(size, size)
        self._v = 0.0
        self._target = 0
        self.anim = QVariantAnimation(self)
        self.anim.valueChanged.connect(self._tick)

    def _tick(self, v):
        self._v = v
        self.update()

    def set_score(self, score, animate=True):
        self._target = score
        self.anim.stop()
        self.anim.setStartValue(0.0 if animate else float(score))
        self.anim.setEndValue(float(score))
        self.anim.setDuration(1200)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(14, 14, self.width() - 28, self.height() - 28)
        pen = QPen(QColor("#FFE3EF"), 14, Qt.SolidLine, Qt.RoundCap)
        p.setPen(pen)
        p.drawArc(r, 0, 360 * 16)
        col = "#3BC47A" if self._target >= 75 else "#FFB84D" if self._target >= 50 else CORAL
        pen.setColor(QColor(col))
        p.setPen(pen)
        p.drawArc(r, 90 * 16, -int(360 * 16 * self._v / 100))
        p.setPen(QColor(INK))
        f = QFont("Segoe UI", int(self.width() * 0.17), QFont.Bold)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter, f"{int(self._v)}")


# ======================= FITUR TAMBAHAN =======================
import os
import random
import tempfile
import threading
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtGui import QPdfWriter, QPageSize, QTextDocument, QLinearGradient
from PySide6.QtWidgets import QFrame, QFileDialog


def heart_path(cx, cy, s):
    p = QPainterPath()
    p.moveTo(cx, cy + s * 0.9)
    p.cubicTo(cx - s * 1.4, cy - s * 0.2, cx - s * 0.6, cy - s * 1.1, cx, cy - s * 0.35)
    p.cubicTo(cx + s * 0.6, cy - s * 1.1, cx + s * 1.4, cy - s * 0.2, cx, cy + s * 0.9)
    return p


class HeartsFrame(QFrame):
    """Frame dengan hati-hati kecil yang melayang naik (animasi latar)."""

    def __init__(self, color=QColor(255, 255, 255, 110), count=14):
        super().__init__()
        self.color = color
        self.hearts = [[random.random(), random.random(), random.uniform(0.0015, 0.004),
                        random.uniform(5, 13), random.random() * 6.28] for _ in range(count)]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._step)
        self.timer.start(40)

    def _step(self):
        for h in self.hearts:
            h[1] -= h[2]
            h[4] += 0.05
            if h[1] < -0.05:
                h[0], h[1] = random.random(), 1.05
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(self.color)
        for x, y, _, s, ph in self.hearts:
            p.drawPath(heart_path(x * self.width() + math.sin(ph) * 8, y * self.height(), s))


class SkorChart(QWidget):
    """Grafik garis tren skor dengan animasi 'menggambar'."""

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(150)
        self.data = []
        self._p = 1.0
        self.anim = QVariantAnimation(self)
        self.anim.valueChanged.connect(self._tick)

    def _tick(self, v):
        self._p = v
        self.update()

    def set_data(self, data):
        self.data = data
        self.anim.stop()
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setDuration(1100)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if len(self.data) < 2:
            p.setPen(QColor("#B08AA0"))
            p.drawText(self.rect(), Qt.AlignCenter, "Belum cukup data — ayo cek kulit dulu! 🌸")
            return
        l, r, t, b = 12, w - 12, 22, h - 14
        p.setPen(QPen(QColor("#FFE3EF"), 1))
        for v in (0, 50, 100):
            y = b - (b - t) * v / 100
            p.drawLine(l, int(y), r, int(y))
        n = len(self.data)
        pts = [QPointF(l + (r - l) * i / (n - 1), b - (b - t) * s / 100) for i, s in enumerate(self.data)]
        p.setClipRect(QRectF(0, 0, w * self._p, h))
        line = QPainterPath(pts[0])
        for pt in pts[1:]:
            line.lineTo(pt)
        area = QPainterPath(line)
        area.lineTo(pts[-1].x(), b)
        area.lineTo(pts[0].x(), b)
        g = QLinearGradient(0, t, 0, b)
        g.setColorAt(0, QColor(255, 126, 182, 120))
        g.setColorAt(1, QColor(255, 126, 182, 10))
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawPath(area)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#FF5C9A"), 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(line)
        for pt, s in zip(pts, self.data):
            p.setPen(QPen(QColor("#FF5C9A"), 3))
            p.setBrush(Qt.white)
            p.drawEllipse(pt, 5, 5)
            p.setPen(QColor(INK))
            p.drawText(QRectF(pt.x() - 20, pt.y() - 24, 40, 18), Qt.AlignCenter, str(s))


class Speaker(QObject):
    """Text-to-speech bahasa Indonesia (gTTS, butuh internet) -> diputar lewat Qt Multimedia."""
    ready = Signal(str)
    failed = Signal(str)

    def speak(self, text):
        threading.Thread(target=self._run, args=(text,), daemon=True).start()

    def _run(self, text):
        try:
            from gtts import gTTS
            path = os.path.join(tempfile.gettempdir(), "skincek_tts.mp3")
            gTTS(text, lang="id").save(path)
            self.ready.emit(path)
        except Exception as e:  # tidak ada internet / library
            self.failed.emit(str(e)[:120])


def export_pdf(parent, analisis, jenis, path=None):
    path = path or QFileDialog.getSaveFileName(parent, "Simpan PDF", "hasil_skincek.pdf", "PDF (*.pdf)")[0]
    if not path:
        return None
    rek = "".join(f"<li>{r['nama']} ({r['kategori']}) — Rp {r['harga']:,}</li>".replace(",", ".")
                  for r in analisis.rekomendasi_list())
    html = (f"<h1 style='color:#E8559A'>SkinCek 💖 Hasil Cek Kulit</h1><p>Tanggal: {analisis.tanggal if hasattr(analisis,'tanggal') else ''}</p>"
            f"<h2>Jenis kulit: {jenis}</h2><h2>Skor: {analisis.skor}/100</h2>"
            f"<p><b>Masalah:</b> {', '.join(analisis.masalah_list()) or '-'}</p>"
            f"<p><b>Catatan:</b> {analisis.catatan or '-'}</p><h3>Rekomendasi produk</h3><ul>{rek}</ul>")
    w = QPdfWriter(path)
    w.setPageSize(QPageSize(QPageSize.A4))
    doc = QTextDocument()
    doc.setHtml(html)
    doc.print_(w)
    return path



# ======================= LOTTIE, SUARA, UTILITAS =======================
import sys
from pathlib import Path
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel


def resource_path(rel: str) -> str:
    """Path file aset, bekerja saat dijalankan biasa maupun setelah di-build PyInstaller."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return str(base / rel)


class LottieWidget(QLabel):
    """Memutar animasi Lottie (.json). Frame dirender oleh rlottie-python -> Pillow -> QPixmap."""

    def __init__(self, path="assets/heart.json", size=160):
        super().__init__()
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        self.frames, self.i = [], 0
        try:
            from rlottie_python import LottieAnimation
            anim = LottieAnimation.from_file(resource_path(path))
            total = anim.lottie_animation_get_totalframe()
            self.interval = int(1000 / (anim.lottie_animation_get_framerate() or 30))
            for n in range(total):
                im = anim.render_pillow_frame(frame_num=n, width=size, height=size).convert("RGBA")
                q = QImage(im.tobytes("raw", "RGBA"), size, size, QImage.Format_RGBA8888).copy()
                self.frames.append(QPixmap.fromImage(q))
        except Exception:
            self.setText("💖")
            self.setStyleSheet("font-size:%dpx;" % int(size * 0.5))
            return
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._next)
        self.timer.start(self.interval)
        self._next()

    def _next(self):
        self.setPixmap(self.frames[self.i])
        self.i = (self.i + 1) % len(self.frames)


SINONIM = {
    "jerawat": ["jerawat", "jerawatan", "acne", "bruntusan"], "komedo": ["komedo", "pori", "hitam di hidung"],
    "kusam": ["kusam", "pucat", "tidak cerah", "gelap"], "flek": ["flek", "bintik", "noda", "hiperpigmentasi"],
    "kemerahan": ["merah", "kemerahan", "iritasi", "perih"], "mengelupas": ["mengelupas", "bersisik", "kering", "kelupas"],
}


def cocokkan_masalah(teks, masalah_rows):
    """Mencocokkan ucapan pengguna dengan master masalah (berdasarkan kata kunci & sinonim). Mengembalikan list id."""
    t = teks.lower()
    hasil = []
    for m in masalah_rows:
        nama = m["nama"].lower()
        kata = [nama] + [s for key, syn in SINONIM.items() if key in nama for s in syn]
        if any(k in t for k in kata):
            hasil.append(m["id"])
    return hasil


class VoiceInput(QObject):
    """Input suara bahasa Indonesia: SpeechRecognition + PyAudio (mikrofon) -> teks."""
    heard = Signal(str)
    failed = Signal(str)

    def listen(self):
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.Microphone() as src:
                r.adjust_for_ambient_noise(src, duration=0.6)
                audio = r.listen(src, timeout=6, phrase_time_limit=8)
            self.heard.emit(r.recognize_google(audio, language="id-ID"))
        except Exception as e:
            self.failed.emit(f"{type(e).__name__}: {str(e)[:90]}")
