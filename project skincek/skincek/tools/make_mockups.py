"""Membuat mockup 'jendela Windows' untuk tiap halaman + papan alur lengkap, memakai Pillow."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "docs/img/raw", ROOT / "docs/img/mockup"
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
F = lambda p, s: ImageFont.truetype(p, s)

PAGES = [("01_splash", "Splash Screen", False), ("02_login", "Login", True), ("03_register", "Registrasi", True),
         ("04_dashboard", "Dashboard", True), ("05_cek_kulit", "Cek Kulit", True), ("06_hasil", "Hasil Analisis", True),
         ("07_rutinitas", "Rutinitas Harian", True), ("08_riwayat", "Riwayat (Transaksi)", True),
         ("09_produk", "Katalog Produk", True), ("10_form_produk", "Form Tambah / Ubah", True),
         ("11_jenis_kulit", "Master Jenis Kulit", True), ("12_masalah", "Master Masalah Kulit", True),
         ("13_langkah_rutinitas", "Master Langkah Rutinitas", True), ("14_pengguna", "Master Pengguna", True),
         ("15_logout", "Logout / Perpisahan", False)]


def gradient(w, h, c1, c2):
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        col.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return col.resize((w, h))


def window(shot, title, titlebar=True):
    sw, sh = shot.size
    TB = 40 if titlebar else 0
    mx, mt, mb = 70, 55, 110
    W, H = sw + 2 * mx, sh + TB + mt + mb
    desk = gradient(W, H, (255, 205, 226), (190, 160, 255)).convert("RGBA")
    d = ImageDraw.Draw(desk)
    for cx, cy, r, a in [(150, 120, 190, 40), (W - 200, 260, 260, 35), (W // 2, H - 80, 220, 30)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
    # bayangan jendela
    ww, wh = sw, sh + TB
    sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer).rounded_rectangle((mx, mt + 12, mx + ww, mt + wh + 12), 14, fill=(90, 20, 70, 110))
    desk.alpha_composite(sh_layer.filter(ImageFilter.GaussianBlur(16)))
    win = Image.new("RGBA", (ww, wh), (255, 255, 255, 255))
    if titlebar:
        td = ImageDraw.Draw(win)
        td.rectangle((0, 0, ww, TB), fill=(255, 247, 251))
        ic = Image.open(ROOT / "assets/icon.png").convert("RGBA").resize((22, 22), Image.LANCZOS)
        win.alpha_composite(ic, (14, 9))
        td.text((46, 7), f"SkinCek — {title}", font=F(FM, 17), fill=(74, 32, 64))
        for i, sym in enumerate(("min", "max", "close")):
            x = ww - 46 * (3 - i) + 23
            c = (74, 32, 64)
            if sym == "min":
                td.line((x - 6, 21, x + 6, 21), fill=c, width=2)
            elif sym == "max":
                td.rectangle((x - 6, 14, x + 6, 26), outline=c, width=2)
            else:
                td.line((x - 6, 14, x + 6, 26), fill=c, width=2)
                td.line((x - 6, 26, x + 6, 14), fill=c, width=2)
    win.paste(shot.convert("RGBA"), (0, TB))
    mask = Image.new("L", (ww, wh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ww, wh), 12, fill=255)
    desk.paste(win, (mx, mt), mask)
    # taskbar
    tb = Image.new("RGBA", (W, 56), (255, 255, 255, 170))
    desk.alpha_composite(tb, (0, H - 56))
    d = ImageDraw.Draw(desk)
    cx = W // 2 - 60
    for i, col in enumerate([(255, 126, 182), (255, 126, 182), (166, 108, 255), (255, 166, 207)]):
        d.rounded_rectangle((cx + (i % 2) * 14 - 40, H - 40 + (i // 2) * 14, cx + (i % 2) * 14 - 28, H - 40 + (i // 2) * 14 + 12), 3, fill=col)
    desk.alpha_composite(Image.open(ROOT / "assets/icon.png").convert("RGBA").resize((34, 34), Image.LANCZOS), (cx + 12, H - 46))
    d.rounded_rectangle((cx + 12, H - 8, cx + 46, H - 5), 2, fill=(232, 85, 154))
    d.text((W - 130, H - 44), "09.41", font=F(FM, 15), fill=(74, 32, 64))
    d.text((W - 150, H - 24), "18/12/2026", font=F(FM, 13), fill=(74, 32, 64))
    return desk.convert("RGB")


def flow_board(items):
    cols, tw = 5, 330
    th_pad, gap = 70, 70
    rows = (len(items) + cols - 1) // cols
    W = cols * tw + (cols + 1) * gap
    cell_h = 300
    H = 170 + rows * (cell_h + gap) + 20
    img = gradient(W, H, (255, 240, 246), (255, 214, 231)).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((gap, 40), "Alur Aplikasi SkinCek", font=F(FB, 52), fill=(232, 85, 154))
    d.text((gap, 108), "dari aplikasi dibuka sampai pengguna logout", font=F(FM, 26), fill=(120, 60, 100))
    pos = []
    for i, (name, label, im) in enumerate(items):
        r, c = divmod(i, cols)
        if r % 2 == 1:
            c = cols - 1 - c  # pola ular
        x, y = gap + c * (tw + gap), 170 + r * (cell_h + gap)
        pos.append((x, y))
        t = im.copy()
        t.thumbnail((tw, cell_h - 50))
        card = Image.new("RGB", (tw, cell_h), "white")
        card.paste(t, ((tw - t.width) // 2, 8))
        cd = ImageDraw.Draw(card)
        cd.text((16, cell_h - 38), label, font=F(FM, 20), fill=(74, 32, 64))
        m = Image.new("L", (tw, cell_h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, tw, cell_h), 18, fill=255)
        img.paste(card, (x, y), m)
        d.ellipse((x - 16, y - 16, x + 30, y + 30), fill=(232, 85, 154))
        d.text((x + 7 - (6 if i >= 9 else 0), y - 10), str(i + 1), font=F(FB, 24), fill="white")
    col = (232, 85, 154)

    def arrow(p, q):
        d.line([p, q], fill=col, width=6)
        import math
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        d.polygon([q, (q[0] - 20 * math.cos(a - 0.45), q[1] - 20 * math.sin(a - 0.45)),
                   (q[0] - 20 * math.cos(a + 0.45), q[1] - 20 * math.sin(a + 0.45))], fill=col)

    for i in range(len(pos) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            if x2 > x1:
                arrow((x1 + tw + 6, y1 + cell_h // 2), (x2 - 6, y2 + cell_h // 2))
            else:
                arrow((x1 - 6, y1 + cell_h // 2), (x2 + tw + 6, y2 + cell_h // 2))
        else:
            arrow((x1 + tw // 2, y1 + cell_h + 4), (x2 + tw // 2, y2 - 6))
    return img


items = []
for name, label, bar in PAGES:
    shot = Image.open(RAW / f"{name}.png").convert("RGB")
    win = window(shot, label, bar)
    win.save(OUT / f"{name}.png")
    items.append((name, f"{len(items) + 1}. {label}", win))
flow_board(items).save(ROOT / "docs/img/diagram/alur_halaman.png")
print("mockup & papan alur selesai:", len(items))
