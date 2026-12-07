"""Analisis kulit sederhana (estimasi kasar, BUKAN diagnosis medis).
Menggabungkan jawaban kuis + ciri foto (kecerahan, kemerahan, kilap, tekstur)."""
from PIL import Image, ImageStat, ImageFilter


def _clamp(v, lo=0, hi=100):
    return int(max(lo, min(hi, v)))


def analyze(path, answers):
    a_oil, a_acne, a_sleep = answers
    im = Image.open(path).convert("RGB")
    w, h = im.size
    # ambil area tengah (perkiraan wajah)
    im = im.crop((int(w * .25), int(h * .15), int(w * .75), int(h * .85))).resize((200, 240))
    gray = im.convert("L")
    n = 200 * 240

    bright = ImageStat.Stat(gray).mean[0] / 255
    r, g, _b = ImageStat.Stat(im).mean
    redness = max(0.0, (r - g) / 255)
    shine = sum(gray.histogram()[235:]) / n
    texture = ImageStat.Stat(gray.filter(ImageFilter.FIND_EDGES)).mean[0] / 255

    quiz_oil = [10, 35, 70, 88][a_oil]
    quiz_acne = [8, 35, 70][a_acne]
    oil_level = 0.6 * quiz_oil + 0.4 * _clamp(shine * 800)
    acne_level = 0.6 * quiz_acne + 0.4 * _clamp(redness * 400)

    oil = _clamp(100 - abs(oil_level - 45) * 1.6)
    hydration = _clamp(85 - max(0, 40 - oil_level) * 1.1 - texture * 150)
    acne = _clamp(100 - acne_level)
    glow = _clamp(40 + bright * 70 + [-10, 0, 8][a_sleep])
    score = _clamp(hydration * .3 + oil * .25 + acne * .25 + glow * .2)

    base = "Kering" if oil_level < 30 else "Berminyak" if oil_level > 65 else "Normal"
    skin_type = base + (" + Jerawat" if acne_level > 50 else "")
    return dict(type=skin_type, tag=base if acne_level <= 50 else "Jerawat",
                score=score, hydration=hydration, oil=oil, acne=acne, glow=glow)
