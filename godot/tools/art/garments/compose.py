# compose.py LAYERS OUT [PIECES] [SKIN] [HAIR] — a coach picture (coach_portrait*.gd layers in LAYERS:
# index.json, body_*.webp, <piece>.webp) put together as the game does, tinted, onto a flat grey: OUT.png

import sys, json, numpy as np
from PIL import Image
d, out = sys.argv[1], sys.argv[2]; pieces = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else []
skin = np.array([float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0.96,0.85,0.62").split(",")])
hair = np.array([float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else "0.85,0.35,0.1").split(",")])
ix = json.load(open(f"{d}/index.json")); W, H = ix["canvas"]
lin = lambda c: np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c < 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, None), 1 / 2.4) - 0.055)
L = lambda n: np.asarray(Image.open(f"{d}/{n}.webp").convert("RGBA")).astype(float) / 255
x, y, w, h = ix["layers"]["body_lit"]
p, m, lt = L("body_lit"), L("body_mask"), L("body_light")
c = lin(p[..., :3]); lum = (c * [0.299, 0.587, 0.114]).sum(-1, keepdims=True)
c = c * (1 - m[..., :1]) + lin(skin) * np.minimum(lum / ix["skin_ref"], 1.1) * m[..., :1]
c = c * (1 - m[..., 1:2]) + lin(hair) * np.minimum(lum / ix["hair_ref"], 1.1) * m[..., 1:2]
c = srgb(c * (1 + (2 * lin(lt[..., :3]) - 1) * lt[..., 3:]))
canvas = np.ones((H, W, 3)) * [0.91, 0.93, 0.95]
def over(rgb, a, x, y):
    h, w = a.shape[:2]; canvas[y:y+h, x:x+w] = canvas[y:y+h, x:x+w] * (1 - a) + rgb * a
over(np.clip(c, 0, 1), p[..., 3:], x, y)
ORDER = ["mark", "cape", "pants", "skirt", "boots", "torso", "shoulders", "bracelets", "hat", "weapon", "pet"]
ps = sorted((q for q in pieces if q in ix["pieces"]), key=lambda q: ORDER.index(ix["pieces"][q]["slot"]))
for q in ps:
    a = L(q); x, y, w, h = ix["pieces"][q]["rect"]; over(a[..., :3], a[..., 3:], x, y)
Image.fromarray((canvas * 255).astype(np.uint8)).save(out)
