"""Membuat animasi Lottie (JSON) 'hati berdenyut + hati kecil melayang' untuk splash, hasil, dan logout."""
import json, sys
from pathlib import Path

PINK = [1, 0.36, 0.6, 1]
LAV = [0.65, 0.42, 1, 1]
EASE = {"i": {"x": [0.5] * 3, "y": [1] * 3}, "o": {"x": [0.5] * 3, "y": [0] * 3}}
EASE1 = {"i": {"x": [0.5], "y": [1]}, "o": {"x": [0.5], "y": [0]}}


def heart_shape(color):
    return {"ty": "gr", "it": [
        {"ty": "sh", "ks": {"a": 0, "k": {"c": True, "v": [[0, 45], [0, -17.5]],
                                           "o": [[-70, -55], [30, -37.5]], "i": [[70, -55], [-30, -37.5]]}}},
        {"ty": "fl", "c": {"a": 0, "k": color}, "o": {"a": 0, "k": 100}},
        {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [100, 100]},
         "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}}]}


def layer(ind, name, ks, shapes):
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": name, "sr": 1, "ks": ks, "ao": 0, "shapes": shapes,
            "ip": 0, "op": 60, "st": 0, "bm": 0}


def static(v):
    return {"a": 0, "k": v}


main_ks = {"o": static(100), "r": static(0), "p": static([100, 105, 0]), "a": static([0, 0, 0]),
           "s": {"a": 1, "k": [dict(t=0, s=[80, 80, 100], **EASE), dict(t=18, s=[112, 112, 100], **EASE),
                               dict(t=36, s=[84, 84, 100], **EASE), dict(t=60, s=[80, 80, 100])]}}
layers = [layer(1, "heart", main_ks, [heart_shape(PINK)])]
for n, (x, d, col, sc) in enumerate([(35, 0, LAV, 28), (165, 12, PINK, 24), (60, 26, PINK, 20), (140, 34, LAV, 22)]):
    ks = {"o": {"a": 1, "k": [dict(t=d, s=[0], **EASE1), dict(t=d + 12, s=[100], **EASE1), dict(t=d + 26, s=[0])]},
          "r": static(0), "a": static([0, 0, 0]), "s": static([sc, sc, 100]),
          "p": {"a": 1, "k": [dict(t=d, s=[x, 165, 0], **EASE), dict(t=d + 26, s=[x, 40, 0])]}}
    layers.append(layer(n + 2, f"mini{n}", ks, [heart_shape(col)]))
doc = {"v": "5.7.0", "fr": 30, "ip": 0, "op": 60, "w": 200, "h": 200, "nm": "skincek-heart", "ddd": 0,
       "assets": [], "layers": layers}
out = Path(__file__).resolve().parent.parent / "assets" / "heart.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(doc), encoding="utf-8")
print("tersimpan", out)
