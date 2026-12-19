"""Membuat aset visual: maskot PNG (3 pose), logo, dan ikon .ico. Qt merender maskot, Pillow menyusun logo/ikon."""
import os, sys, math, random
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from PySide6.QtWidgets import QApplication
from widgets import Mascot, heart_path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
app = QApplication(sys.argv)


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def render_mascot(pose, size=900):
    m = Mascot(size, pose)
    m.anim.stop()
    m._t = 0.0
    path = OUT / f"mascot_{pose}.png"
    from PySide6.QtGui import QPixmap
    from PySide6.QtCore import Qt
    pm = QPixmap(m.size())
    pm.fill(Qt.transparent)  # latar transparan
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QRegion
    from PySide6.QtWidgets import QWidget
    m.render(pm, QPoint(), QRegion(), QWidget.RenderFlag.DrawChildren)  # tanpa latar jendela
    pm.save(str(path))
    return Image.open(path).convert("RGBA")


def gradient(w, h, c1, c2):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        g.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return g.resize((w, h))


def mini_heart(draw, cx, cy, s, fill):
    pts = []
    for k in range(0, 360, 6):
        t = math.radians(k)
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    draw.polygon(pts, fill=fill)


def make_logo(mascot):
    W, H = 1400, 700
    bg = gradient(W, H, (255, 166, 207), (232, 85, 154)).convert("RGBA")
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W, H), radius=70, fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    random.seed(7)
    for _ in range(22):
        mini_heart(d, random.randint(30, W - 30), random.randint(30, H - 30), random.randint(12, 34), (255, 255, 255, random.randint(60, 120)))
    bg.alpha_composite(layer)
    m = mascot.resize((560, int(560 * mascot.height / mascot.width)), Image.LANCZOS)
    bg.alpha_composite(m, (70, (H - m.height) // 2))
    # teks dengan bayangan lembut
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    td.text((690, 215), "SkinCek", font=font(FONT, 150), fill=(255, 255, 255, 255))
    td.text((695, 420), "Kenali kulitmu, rawat", font=font(FONT_R, 46), fill=(255, 245, 250, 255))
    td.text((695, 480), "dengan penuh cinta", font=font(FONT_R, 46), fill=(255, 245, 250, 255))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((698, 227), "SkinCek", font=font(FONT, 150), fill=(150, 20, 90, 150))
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    bg.alpha_composite(txt)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(bg, (0, 0), mask)
    out.save(OUT / "logo.png")


def make_icon(mascot):
    size = 512
    base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(base).rounded_rectangle((0, 0, size, size), radius=110, fill=(255, 240, 246, 255))
    g = gradient(size, size, (255, 166, 207), (232, 85, 154)).convert("RGBA")
    mk = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, size, size), radius=110, fill=255)
    base.paste(g, (0, 0), mk)
    m = mascot.crop(mascot.getbbox())
    m = m.resize((int(size * 0.72), int(size * 0.72 * m.height / m.width)), Image.LANCZOS)
    base.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2))
    base.save(OUT / "icon.png")
    base.save(OUT / "icon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


OUT.mkdir(exist_ok=True)
poses = {p: render_mascot(p) for p in ("normal", "wink", "wow")}
make_logo(poses["normal"])
make_icon(poses["normal"])
print("aset dibuat:", sorted(p.name for p in OUT.iterdir()))
