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
FOTO_INICIO = "fotos/sesion/LaPresumida_Producto_002.jpg"


import math
_BASE = None
_CACHE = {}


_PLATO = None


def chica(alto, ang=0.0, flip=False, plato=False):
    """El personaje del afiche (misma cara siempre) al alto pedido, inclinado ang grados y espejado si flip."""
    global _BASE, _PLATO
    if _BASE is None: _BASE = Image.open(os.path.join(B, "personaje", "presumida.png")).convert("RGBA")
    if plato:
        if _PLATO is None: _PLATO = Image.open(os.path.join(B, "personaje", "presumida-plato.png")).convert("RGBA")
        k = (alto, "plato")
        if k not in _CACHE: _CACHE[k] = _PLATO.resize((int(_PLATO.width * alto / _PLATO.height), alto), Image.LANCZOS)
        im = _CACHE[k]
        return im.rotate(ang, resample=Image.BICUBIC, expand=True) if abs(ang) > 0.2 else im
    k = (alto, flip)
    if k not in _CACHE:
        b = _BASE
        if flip:  # espejado, pero con "La Presumida" de la remera derecho
            caja = (308, 693, 538, 754); b = _BASE.transpose(Image.FLIP_LEFT_RIGHT)
            b.paste(_BASE.crop(caja), (_BASE.width - caja[2], caja[1]))
        _CACHE[k] = b.resize((int(b.width * alto / b.height), alto), Image.LANCZOS)
    im = _CACHE[k]
    return im.rotate(ang, resample=Image.BICUBIC, expand=True) if abs(ang) > 0.2 else im


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def poner(L, alto, x, dy=0, ang=0.0, flip=False, sx=1.0, plato=False, sy=1.0):
    """Pega el personaje con el centro en x, apoyado abajo (dy negativo = salta). sx<1 = está girando; sy = aplasta/estira."""
    c = chica(alto, ang, flip, plato)
    if abs(sx - 1) > 0.01 or abs(sy - 1) > 0.01: c = c.resize((max(2, int(c.width * sx)), max(2, int(c.height * sy))), Image.LANCZOS)
    L.paste(c, (int(x - c.width / 2), int(H - c.height + 70 + dy)), c)
    return c


def salto(t, cada=0.9, alto=70):
    f = (t % cada) / cada; return -alto * math.sin(math.pi * f) if f < 0.45 / cada * cada else 0


def centro(d, t, y, f, col):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)


def partir(d, t, f, ancho):
    ls, cur = [], ""
    for p in t.split():
        if d.textlength((cur + " " + p).strip(), font=f) <= ancho: cur = (cur + " " + p).strip()
        else: ls.append(cur); cur = p
    return ls + [cur]


def globo(L, t, x, y, cola="der"):
    d = ImageDraw.Draw(L); f = sans(58, "SemiBold"); w = d.textlength(t, font=f)
    d.rounded_rectangle((x, y, x + w + 70, y + 110), 55, fill=(255, 255, 255), outline=MOSTAZA, width=5)
    if cola == "der": d.polygon([(x + w + 10, y + 105), (x + w + 60, y + 165), (x + w - 40, y + 105)], fill=(255, 255, 255))
    else: d.polygon([(x + 60, y + 105), (x + 10, y + 165), (x + 110, y + 105)], fill=(255, 255, 255))
    d.text((x + 35, y + 22), t, font=f, fill=TX)


def cuadros():
    base0 = fondo_club()[0]
    # 0) gancho: plato de ñoquis a pantalla completa, ella entra corriendo
    ph0 = tenir(cargar(FOTO_INICIO, W, H), 0.18)
    n = int(3.0 * FPS)
    for i in range(n):
        t = i / FPS; z = 1.12 - 0.08 * i / n; ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
        L = ph0.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H)).convert("RGB")
        texto(L, "¿Querés unos\nñoquis perfectos?", 230, serif(108, 700), TERRA)
        if t > 1.1:
            k = suave((t - 1.1) / 0.6); x = W + 300 - k * (W + 300 - 800)
            poner(L, 900, x, dy=salto(t, 0.35, 40) if k < 1 else 0, ang=-6 * (1 - k))
            if t > 1.9: globo(L, "¡Yo te enseño!", 90, 900)
        yield L
    # 1) título: salta dos veces en el centro
    for i in range(int(3.2 * FPS)):
        t = i / FPS; L = base0.copy(); d = ImageDraw.Draw(L)
        f = sans(46, "SemiBold"); tt = "RECETA FÁCIL"; w = d.textlength(tt, font=f)
        d.rounded_rectangle(((W - w) / 2 - 40, 170, (W + w) / 2 + 40, 250), 40, fill=TERRA); d.text(((W - w) / 2, 182), tt, font=f, fill=CREMA)
        for k, tt in enumerate(TITULO): centro(d, tt, 300 + k * 130, serif(118 if k == 0 else 92, 700), TERRA)
        dy = -90 * abs(math.sin(math.pi * t / 0.8)) if t < 1.6 else 0
        poner(L, 1180, W / 2, dy=dy, ang=3 * math.sin(t * 5) if t >= 1.6 else 0)
        if t > 1.7: globo(L, "¡Te paso el truco!", 110, 640)
        yield L
    # 2) lo que necesitás: corre del centro a la derecha y se da vuelta para señalar la lista
    for i in range(int(4.2 * FPS)):
        t = i / FPS; L = base0.copy(); d = ImageDraw.Draw(L)
        d.rounded_rectangle((70, 150, W - 70, 1180), 50, fill=(255, 251, 242), outline=MOSTAZA, width=6)
        centro(d, "Lo que necesitás", 200, serif(96, 700), TERRA)
        for k, tt in enumerate(INGREDIENTES):
            if i >= (k + 1) * 0.45 * FPS:
                y = 360 + k * 150; d.ellipse((140, y + 22, 172, y + 54), fill=MOSTAZA)
                d.text((200, y), tt, font=sans(min(62, int(1500 / len(tt))), "Medium"), fill=TX)
        k = suave(t / 0.7); x = W / 2 + k * (W - 300 - W / 2)
        poner(L, 720, x, dy=salto(t, 0.3, 35) if t < 0.7 else 0, flip=t > 0.7, ang=(4 * math.sin(t * 4) if t > 0.7 else -5))
        if t > 0.9: globo(L, "¡Anotá!", 120, 1340)
        yield L
    # 3) pasos: aparece alternando de costado, se da vuelta para señalar el cartel y salta
    for n, (paso, dice) in enumerate(PASOS, 1):
        izq = n % 2 == 1
        for i in range(int(3.0 * FPS)):
            t = i / FPS; L = base0.copy(); d = ImageDraw.Draw(L)
            d.ellipse((W // 2 - 130, 200, W // 2 + 130, 460), fill=TERRA)
            centro(d, str(n), 225, sans(190, "Bold"), CREMA)
            d.rounded_rectangle((70, 520, W - 70, 1130), 50, fill=(255, 251, 242), outline=MOSTAZA, width=6)
            centro(d, f"Paso {n}", 570, serif(70, 600, it=True), (150, 110, 50))
            f = serif(92, 700); ls = partir(d, paso, f, W - 260)
            y = 830 - len(ls) * 55
            for l in ls: centro(d, l, y, f, TERRA); y += 112
            k = suave(t / 0.45); destino = 300 if izq else W - 300
            x = (-250 + k * (destino + 250)) if izq else (W + 250 - k * (W + 250 - destino))
            gesto = n % 3; sx, sy, fl = 1.0, 1.0, izq; dy, ang = 0, 0.0
            if t < 0.45: dy = salto(t, 0.3, 30); ang = -7 if izq else 7
            elif gesto == 0:  # salto con aplastada al caer
                f = (t - 0.45) / 0.55
                if f < 1: dy = -80 * math.sin(math.pi * f)
                elif f < 1.25: sy = 1 - 0.08 * math.sin(math.pi * (f - 1) / 0.25); sx = 1 + 0.05 * math.sin(math.pi * (f - 1) / 0.25)
                ang = 2 * math.sin(t * 3)
            elif gesto == 1:  # bamboleo rápido, como diciendo "¡eso!"
                ang = 9 * math.sin((t - 0.45) * 11) * max(0, 1 - (t - 0.45) / 1.6)
            else:  # giro sobre sí misma
                f = (t - 0.6) / 0.7
                if 0 <= f <= 1:
                    c_ = math.cos(2 * math.pi * f); sx = max(0.06, abs(c_)); fl = izq if c_ >= 0 else not izq
                ang = 2 * math.sin(t * 3) if f > 1 else 0
            poner(L, 660, x, dy=dy, ang=ang, flip=fl, sx=sx, sy=sy)
            if t > 0.6:
                gx = 520 if izq else 80; globo(L, dice, gx, 1230, "izq" if izq else "der")
            yield L
    # 3b) ¡y quedan así!: sube desde abajo con el plato en las manos y lo muestra
    for i in range(int(3.4 * FPS)):
        t = i / FPS; L = base0.copy(); d = ImageDraw.Draw(L)
        centro(d, "¡Y quedan así!", 230, serif(120, 700), TERRA)
        k = suave(t / 0.7); dy = (1 - k) * 900 - (45 * abs(math.sin(math.pi * (t - 0.7) / 0.5)) if 0.7 < t < 1.7 else 0)
        poner(L, 1240, W / 2, dy=dy, ang=3 * math.sin(t * 3.5) if t > 0.7 else 0, plato=True)
        if t > 1.0: globo(L, "¡Mirá qué pinta!", 80, 470)
        yield L
    # 4) plato final: cruza corriendo y se planta señalando el plato
    ph = tenir(cargar(FOTO_FINAL, W, H), 0.25)
    for i in range(int(3.4 * FPS)):
        t = i / FPS; z = 1 + 0.05 * i / (3.4 * FPS); ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
        L = ph.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H)).convert("RGB")
        texto(L, "Ñoquis de\nLa Presumida,\nlistos en minutos", 250, serif(104, 700), TERRA)
        k = suave(t / 0.9); x = -300 + k * (W - 280 + 300)
        poner(L, 780, x, dy=salto(t, 0.3, 40) if k < 1 else -40 * abs(math.sin(math.pi * (t - 0.9) / 0.6)) * (t < 2.1),
              ang=-6 if k < 1 else 3 * math.sin(t * 4), flip=k < 1)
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
