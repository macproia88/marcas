"""Reel de receta con el personaje de La Presumida (clip de Gaby: personaje/presumida-salta.mp4).
Uso: python3 receta_personaje.py  -> videos/receta-fileto.mp4 (+ -mudo, -portada)
"""
import os, sys, subprocess, tempfile, glob
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import W, H, FPS, BORDO as TERRA, MOSTAZA, CREMA, TX, fondo_club, cargar
from semana import B, serif, sans
from viral_serie import texto, cierre, tenir

SALIDA = os.path.join(B, "videos", "receta-noquis.mp4")
TITULO = ["Ñoquis perfectos", "en 5 pasos"]
INGREDIENTES = ["Ñoquis de La Presumida", "Una olla grande", "Mucha agua", "Sal gruesa", "Una espumadera"]
PASOS = [("Llená la olla con mucha agua y llevala a hervor", "¡Que sobre agua!"),
         ("Cuando hierva, salá el agua", "Recién ahí, ¿eh?"),
         ("Echá los ñoquis de a poco, sin amontonar", "Con cariño..."),
         ("Cuando suben a la superficie, están listos", "¡Ese es el truco!"),
         ("Sacalos con espumadera directo a la salsa", "¡A comer!")]
FOTO_FINAL = "fotos/redes/plato-noquis-tuco.jpg"


def personaje():
    """El personaje del afiche (personaje/presumida.png, misma cara siempre), animado: se balancea y respira."""
    import math
    base = Image.open(os.path.join(B, "personaje", "presumida.png")).convert("RGBA")
    out = []
    for k in range(60):
        ang = 2.2 * math.sin(2 * math.pi * k / 60); s = 1 + 0.018 * math.sin(2 * math.pi * k / 30)
        im = base.resize((int(base.width * s), int(base.height * s)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        out.append(im)
    return out


def chica(seq, i, alto):
    im = seq[i % len(seq)]; return im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)


def centro(d, t, y, f, col):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)


def partir(d, t, f, ancho):
    ls, cur = [], ""
    for p in t.split():
        if d.textlength((cur + " " + p).strip(), font=f) <= ancho: cur = (cur + " " + p).strip()
        else: ls.append(cur); cur = p
    return ls + [cur]


def globo(L, t, x, y):
    d = ImageDraw.Draw(L); f = sans(58, "SemiBold"); w = d.textlength(t, font=f)
    d.rounded_rectangle((x, y, x + w + 70, y + 110), 55, fill=(255, 255, 255), outline=MOSTAZA, width=5)
    d.polygon([(x + w + 10, y + 105), (x + w + 60, y + 165), (x + w - 40, y + 105)], fill=(255, 255, 255))
    d.text((x + 35, y + 22), t, font=f, fill=TX)


def cuadros():
    seq = personaje(); base0 = fondo_club()[0]
    # 1) presentación
    for i in range(int(3.4 * FPS)):
        L = base0.copy(); d = ImageDraw.Draw(L)
        f = sans(46, "SemiBold"); t = "RECETA FÁCIL"; w = d.textlength(t, font=f)
        d.rounded_rectangle(((W - w) / 2 - 40, 170, (W + w) / 2 + 40, 250), 40, fill=TERRA); d.text(((W - w) / 2, 182), t, font=f, fill=CREMA)
        for k, t in enumerate(TITULO): centro(d, t, 300 + k * 130, serif(118 if k == 0 else 92, 700), TERRA)
        c = chica(seq, i, 1180); L.paste(c, ((W - c.width) // 2, H - c.height + 70), c)
        if i > 0.9 * FPS: globo(L, "¡Te paso mi receta!", 110, 640)
        yield L
    # 2) ingredientes
    for i in range(int(4.0 * FPS)):
        L = base0.copy(); d = ImageDraw.Draw(L)
        d.rounded_rectangle((70, 150, W - 70, 1180), 50, fill=(255, 251, 242), outline=MOSTAZA, width=6)
        centro(d, "Lo que necesitás", 200, serif(96, 700), TERRA)
        for k, t in enumerate(INGREDIENTES):
            if i >= (k + 1) * 0.45 * FPS:
                y = 360 + k * 150; d.ellipse((140, y + 22, 172, y + 54), fill=MOSTAZA)
                d.text((200, y), t, font=sans(min(62, int(1500 / len(t))), "Medium"), fill=TX)
        c = chica(seq, i + 20, 700); L.paste(c, (W - c.width - 40, H - c.height + 70), c)
        globo(L, "¡Anotá!", 120, 1340)
        yield L
    # 3) pasos
    for n, (paso, dice) in enumerate(PASOS, 1):
        for i in range(int(2.9 * FPS)):
            L = base0.copy(); d = ImageDraw.Draw(L)
            d.ellipse((W // 2 - 130, 200, W // 2 + 130, 460), fill=TERRA)
            centro(d, str(n), 225, sans(190, "Bold"), CREMA)
            d.rounded_rectangle((70, 520, W - 70, 1130), 50, fill=(255, 251, 242), outline=MOSTAZA, width=6)
            centro(d, f"Paso {n}", 570, serif(70, 600, it=True), (150, 110, 50))
            f = serif(92, 700); ls = partir(d, paso, f, W - 260)
            y = 830 - len(ls) * 55
            for l in ls: centro(d, l, y, f, TERRA); y += 112
            c = chica(seq, i + 40 * n, 640); L.paste(c, ((W - c.width) // 2 + 120, H - c.height + 70), c)
            if i > 0.5 * FPS: globo(L, dice, 80, 1230)
            yield L
    # 4) foto final
    ph = tenir(cargar(FOTO_FINAL, W, H), 0.25)
    for i in range(int(3.2 * FPS)):
        z = 1 + 0.05 * i / (3.2 * FPS); ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
        L = ph.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H)).convert("RGB")
        texto(L, "Ñoquis de\nLa Presumida,\nlistos en minutos", 250, serif(104, 700), TERRA)
        c = chica(seq, i, 760); L.paste(c, (W - c.width - 20, H - c.height + 70), c)
        yield L
    c = cierre()
    for i in range(int(2.4 * FPS)): yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-c", "copy", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(n / FPS, 1))
