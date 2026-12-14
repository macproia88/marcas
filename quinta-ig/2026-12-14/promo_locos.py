"""Súper promo de locos semana 15-18/12: post 4:5 y historia 9:16 (Poppins)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FU = os.path.join(B, "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
FOTO = os.path.join(B, "fotos-limpias", "limpia-09.jpg")
DIAS = [("MAR", "28°"), ("MIÉ", "32°"), ("JUE", "34°"), ("VIE", "30°")]
AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (15, 15, 20)

def fondo(W, H, cy):
    im = Image.open(FOTO).convert("RGB"); s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    y0 = max(0, min(im.height - H, int(im.height * cy) - H // 2)); x0 = (im.width - W) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    g = Image.new("L", (1, H))
    for y in range(H):
        t = y / H; a = 0
        if t < 0.38: a = int(190 * (1 - t / 0.38) ** 1.2)
        if t > 0.5: a = max(a, int(235 * min(1, (t - 0.5) / 0.3) ** 1.1))
        g.putpixel((0, y), a)
    im.paste(Image.new("RGB", (W, H), NEG), (0, 0), g.resize((W, H)))
    return im

def centro(d, W, y, txt, fo, fill, sombra=True):
    w = d.textlength(txt, font=fo)
    if sombra: d.text(((W - w) / 2 + 4, y + 4), txt, font=fo, fill=(0, 0, 0))
    d.text(((W - w) / 2, y), txt, font=fo, fill=fill); return w

def sol(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=AMAR)

def pieza(W, H, out, cy, esc):
    im = fondo(W, H, cy); d = ImageDraw.Draw(im); y = int(60 * esc)
    tag = "ESTA SEMANA"; fo = f(int(40 * esc)); w = d.textlength(tag, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 30, y, (W + w) / 2 + 30, y + int(70 * esc)), radius=40, fill=NAR)
    d.text(((W - w) / 2, y + int(8 * esc)), tag, font=fo, fill=BL); y += int(100 * esc)
    centro(d, W, y, "SÚPER PROMO", f(int(118 * esc)), BL); y += int(135 * esc)
    centro(d, W, y, "DE LOCOS", f(int(150 * esc)), AMAR); y += int(205 * esc)
    return im, d, y

def cierre(im, d, W, y, esc, out):
    # temperaturas
    cw, ch, gap = int(215 * esc), int(150 * esc), int(22 * esc); x = (W - (4 * cw + 3 * gap)) // 2
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    for i in range(4): dc.rounded_rectangle((x + i * (cw + gap), y, x + i * (cw + gap) + cw, y + ch), radius=int(26 * esc), fill=(0, 0, 0, 120))
    im.paste(capa, (0, 0), capa); d = ImageDraw.Draw(im)
    for i, (dia, t) in enumerate(DIAS):
        cx = x + i * (cw + gap)
        sol(d, cx + int(44 * esc), y + int(48 * esc), int(18 * esc))
        d.text((cx + int(76 * esc), y + int(22 * esc)), dia, font=f(int(36 * esc)), fill=BL)
        fo = f(int(66 * esc)); w = d.textlength(t, font=fo); d.text((cx + (cw - w) / 2, y + int(64 * esc)), t, font=fo, fill=AMAR if t >= "32" else BL)
    y += ch + int(30 * esc)
    centro(d, W, y, "DESDE", f(int(46 * esc)), BL); y += int(52 * esc)
    centro(d, W, y, "$120.000", f(int(170 * esc)), AMAR); y += int(205 * esc)
    centro(d, W, y, "Quinta para pasar el día · 10 a 19 h", f(int(40 * esc), "Regular"), BL); y += int(75 * esc)
    t = "¡HABLAME YA!"; fo = f(int(64 * esc)); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 55, y, (W + w) / 2 + 55, y + int(110 * esc)), radius=60, fill=NAR)
    d.text(((W - w) / 2, y + int(14 * esc)), t, font=fo, fill=BL); y += int(135 * esc)
    centro(d, W, y, "Escribinos por mensaje · @quintaelflorido", f(int(34 * esc), "Regular"), BL)
    im.save(out, quality=92)

if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    im, d, y = pieza(1080, 1350, None, 0.6, 0.8); cierre(im, d, 1080, 1350 - int(0.8 * 830), 0.8, os.path.join(aqui, "promo-locos-post.jpg"))
    im, d, y = pieza(1080, 1920, None, 0.56, 1.0); cierre(im, d, 1080, 1920 - 800, 1.0, os.path.join(aqui, "promo-locos-historia.jpg"))
