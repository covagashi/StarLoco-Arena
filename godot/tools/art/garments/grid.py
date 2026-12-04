import sys
from PIL import Image, ImageDraw, ImageFont
# grid.py COACH OUT G1,G2,… — one coach only, today | new per garment, four garments a row (a quick check)
import os
R = os.path.join(os.environ.get("PIPPOP_TEMP", os.path.expanduser("~/codigo/temp")), "garments", "r")
c, out, gs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
f = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", 18)
BOX = {"torso": (510, 600, 1200, 1320), "pants": (510, 1060, 1200, 1870), "boots": (510, 1200, 1200, 1880)}
cw, ch = 230, 240
rows = (len(gs) + 3) // 4
p = Image.new("RGB", (4 * (2 * cw + 10), rows * (ch + 26)), "white"); d = ImageDraw.Draw(p)
for k, g in enumerate(gs):
    x, y = (k % 4) * (2 * cw + 10), (k // 4) * (ch + 26)
    d.text((x + 4, y), g, fill=(0, 0, 0), font=f)
    for i, w in enumerate(("now", "new")):
        im = Image.open(f"{R}/{c}-{g}-{w}.png").crop(BOX[g.split("_")[0]])
        im.thumbnail((cw, ch)); p.paste(im, (x + i * cw, y + 24))
p.save(out)
