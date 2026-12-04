import sys
from PIL import Image, ImageDraw, ImageFont
# sheet.py MINI FIRST "LABEL" G1,G2,… — screen-sized pages, two garments a page: each a row of
# mujer hoy | mujer nueva | hombre hoy | hombre nueva, cropped to where the garment is
# ($OUT/r/<coach>-<g>-{now,new}.png from pass.sh or sets.sh) → $OUT/sheets/<MINI>/<NN>-<g>-<g>.png
import os
OUT = os.path.join(os.environ.get("PIPPOP_TEMP", os.path.expanduser("~/codigo/temp")), "garments")
W = os.path.join(OUT, "r")
mini, n, label, gs = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4].split(",")
out_dir = os.path.join(OUT, "sheets", mini)
os.makedirs(out_dir, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", 30)
f = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", 22)
BOX = {"torso": (510, 600, 1200, 1320), "pants": (510, 1060, 1200, 1870), "skirt": (510, 1000, 1200, 1800),
       "boots": (510, 1200, 1200, 1880), "mark": (510, 560, 1200, 1400),
       "set": (560, 520, 1160, 1880)}
COLS = (("coach_7001", "now", "mujer, hoy"), ("coach_7001", "new", "mujer, nueva"),
        ("coach_7000", "now", "hombre, hoy"), ("coach_7000", "new", "hombre, nueva"))
CW, RH = (456, 450) if not gs[0].startswith("set_") else (456, 930)
STEP = 1 if gs[0].startswith("set_") else 2
for k in range(0, len(gs), STEP):
    pair = gs[k:k + STEP]
    p = Image.new("RGB", (1920, 1080), "white")
    d = ImageDraw.Draw(p)
    d.text((24, 10), f"S55{mini[-1]} · {label} · {n:02d}", fill=(20, 20, 30), font=F)
    for i, c in enumerate(COLS):
        d.text((24 + i * (CW + 16), 58), c[2], fill=(70, 70, 90), font=f)
    for row, g in enumerate(pair):
        y0 = 92 + row * (RH + 34)
        d.text((24, y0 + RH + 2), g, fill=(20, 20, 30), font=f)
        box = BOX[g.split("_")[0]]
        for i, (c, w, _) in enumerate(COLS):
            path = f"{W}/{c}-{g}-{w}.png"
            if not os.path.exists(path):
                d.text((24 + i * (CW + 16) + 20, y0 + RH // 2), "falta", fill=(200, 0, 0), font=F)
                continue
            im = Image.open(path).crop(box)
            s = min(CW / im.width, RH / im.height)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            p.paste(im, (24 + i * (CW + 16) + (CW - im.width) // 2, y0))
    o = f"{out_dir}/{n:02d}-{'-'.join(pair)}.png"
    p.save(o)
    print(o)
    n += 1
