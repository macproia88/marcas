"""Plato de ñoquis dibujado (estilo caricatura) para el personaje -> personaje/plato-noquis.png"""
import os, random, math
from PIL import Image, ImageDraw, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 3; W, H = 900 * S, 520 * S
LINEA = (70, 40, 30)
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
# plato (visto un poco de costado): borde, ala y hondo
d.ellipse((10 * S, 40 * S, 890 * S, 500 * S), fill=(120, 110, 105, 255))           # sombra/espesor
d.ellipse((10 * S, 20 * S, 890 * S, 480 * S), fill=(255, 255, 255, 255), outline=LINEA, width=7 * S)
d.ellipse((150 * S, 95 * S, 750 * S, 400 * S), fill=(236, 233, 228, 255), outline=(190, 185, 180, 255), width=4 * S)
# salsa
r = random.Random(4)
pts = [(450 * S + math.cos(a) * (260 + r.randint(-18, 18)) * S, 250 * S + math.sin(a) * (125 + r.randint(-10, 10)) * S) for a in [i * 2 * math.pi / 22 for i in range(22)]]
d.polygon(pts, fill=(214, 64, 42, 255), outline=LINEA, width=5 * S)
# ñoquis
nq = []
for _ in range(26):
    a = r.random() * 2 * math.pi; rr = r.random() ** 0.6
    nq.append((450 + math.cos(a) * 205 * rr, 240 + math.sin(a) * 92 * rr, r.uniform(-0.6, 0.6)))
for x, y, rot in sorted(nq, key=lambda t: t[1]):
    w, h = 46, 34
    g = Image.new("RGBA", (w * 2 * S, h * 2 * S), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse((4 * S, 4 * S, (2 * w - 4) * S, (2 * h - 4) * S), fill=(250, 214, 120, 255), outline=LINEA, width=4 * S)
    gd.ellipse((14 * S, 10 * S, (w + 4) * S, (h - 2) * S), fill=(255, 236, 170, 255))
    for k in range(4):
        xx = (24 + k * 14) * S; gd.arc((xx - 10 * S, 14 * S, xx + 10 * S, (2 * h - 12) * S), 290, 70, fill=(190, 140, 60, 255), width=3 * S)
    g = g.rotate(math.degrees(rot), resample=Image.BICUBIC, expand=True)
    im.alpha_composite(g, (int(x * S - g.width / 2), int(y * S - g.height / 2)))
# queso rallado
for _ in range(120):
    x = 450 + r.uniform(-1, 1) * 230; y = 245 + r.uniform(-1, 1) * 100
    if ((x - 450) / 240) ** 2 + ((y - 245) / 110) ** 2 < 1: d.ellipse(((x - 3) * S, (y - 2) * S, (x + 3) * S, (y + 2) * S), fill=(255, 250, 225, 255))
# albahaca
for cx, cy, ang in ((470, 190, -30), (520, 205, 25), (440, 215, 80)):
    h = Image.new("RGBA", (140 * S, 70 * S), (0, 0, 0, 0)); hd = ImageDraw.Draw(h)
    hd.ellipse((4 * S, 8 * S, 136 * S, 62 * S), fill=(60, 150, 60, 255), outline=LINEA, width=4 * S)
    hd.line((14 * S, 35 * S, 126 * S, 35 * S), fill=(30, 100, 40, 255), width=3 * S)
    h = h.rotate(ang, resample=Image.BICUBIC, expand=True); im.alpha_composite(h, (int(cx * S - h.width / 2), int(cy * S - h.height / 2)))
# brillo del borde
d.arc((60 * S, 40 * S, 840 * S, 460 * S), 200, 250, fill=(255, 255, 255, 255), width=10 * S)
im = im.resize((W // S, H // S), Image.LANCZOS)
im.save(os.path.join(B, "personaje", "plato-noquis.png")); print("ok")
