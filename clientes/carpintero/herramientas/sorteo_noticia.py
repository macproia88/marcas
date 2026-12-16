"""Reel del sorteo de El Carpintero 3 en formato noticiero "ÚLTIMO MOMENTO" (adaptado del de Delpa, pedido de Juan 15/12).
Premio: mesa plegable 2 m + 2 bancos ($139.900 showroom). Sorteo martes 30/12.
Uso: python3 clientes/carpintero/herramientas/sorteo_noticia.py"""
import os, sys, math, subprocess, tempfile, datetime
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FU = os.path.join(os.path.dirname(B), "lapresumida", "herramientas", "fuentes")
def sans(s, n="Medium"):
    f = ImageFont.truetype(os.path.join(FU, "DMSans.ttf"), s)
    try: f.set_variation_by_axes([14, {"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}.get(n, 500)])
    except Exception: pass
    return f
W, H, FPS = 1080, 1920, 30
# Colores El Carpintero: terracota y madera oscura
ROJO, BLANCO, AMAR, NAVY, NAVY2, GRIS = (181, 83, 42), (255, 255, 255), (232, 176, 104), (31, 24, 18), (70, 48, 32), (215, 205, 192)
VIVO = (230, 30, 40)
LUCES = ((181, 83, 42), (220, 150, 90), (110, 70, 35), (240, 200, 150), (150, 70, 30))
TITULAR = ["Confirman sorteo", "de un set de", "madera maciza"]
REQ = [("1", "Seguí a @elcarpintero3f"), ("2", "Dale me gusta al reel"), ("3", "Etiquetá a 2 amigos")]
ZONAS = ["CABA", "3 de Febrero", "San Martín", "Vicente López", "Ramos Mejía", "San Justo", "Morón", "Hurlingham"]
CINTA = "SORTEO: MESA PLEGABLE + 2 BANCOS · VALUADA EN $139.900 · SORTEO MARTES 30/12 · SEGUÍ A @ELCARPINTERO3F · "
SALIDA = os.path.join(B, "videos", "v2", "sorteo-noticia-carpintero.mp4")
LOGO = Image.open(os.path.join(B, "marca", "logo-cartel.png")).convert("RGBA")
PREMIO = Image.open(os.path.join(B, "catalogo", "p", "1eda63d55ad1.jpg")).convert("RGB")


def logo(L, cx, cy, d):
    if d < 40: return
    w = int(d * 2.1); im = LOGO.resize((w, int(w * LOGO.height / LOGO.width)), Image.LANCZOS)
    L.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def _estudio():
    g = Image.new("RGB", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)))
    luz = Image.new("RGB", (W, H), (0, 0, 0)); ld = ImageDraw.Draw(luz)
    for (x, y, r), c in zip(((180, 300, 160), (900, 420, 200), (540, 1500, 260), (120, 1200, 120), (960, 1150, 140)), LUCES):
        ld.ellipse((x - r, y - r, x + r, y + r), fill=c)
    luz = luz.filter(ImageFilter.GaussianBlur(90))
    g = Image.blend(g, Image.eval(luz, lambda v: v), 0.35)
    d = ImageDraw.Draw(g)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(255, 255, 255), width=1)
    return Image.blend(g, Image.new("RGB", (W, H), NAVY), 0.25)
ESTUDIO = _estudio()


def marco(L, t):
    d = ImageDraw.Draw(L)
    # EN VIVO + hora
    if int(t * 2) % 2 == 0: d.ellipse((60, 92, 96, 128), fill=VIVO)
    d.text((112, 84), "EN VIVO", font=sans(46, "Bold"), fill=BLANCO)
    hora = (datetime.datetime(2026, 12, 16, 21, 0) + datetime.timedelta(seconds=int(t))).strftime("%H:%M")
    f = sans(46, "SemiBold"); w = d.textlength(hora, font=f); d.text((W - 60 - w, 84), hora, font=f, fill=BLANCO)
    # cinta inferior que corre
    d.rectangle((0, H - 250, W, H - 170), fill=AMAR)
    d.rectangle((0, H - 250, 260, H - 170), fill=ROJO); d.text((28, H - 236), "URGENTE", font=sans(44, "Bold"), fill=BLANCO)
    f = sans(44, "Bold"); txt = CINTA * 4; off = (t * 260) % d.textlength(CINTA, font=f)
    cinta = Image.new("RGB", (W - 260, 80), AMAR); cd = ImageDraw.Draw(cinta); cd.text((20 - off, 14), txt, font=f, fill=NAVY)
    L.paste(cinta, (260, H - 250))


def placa(L, y, texto, k, col=ROJO, tam=96, colt=BLANCO):
    """Barra de zócalo que entra barriendo desde la izquierda."""
    d = ImageDraw.Draw(L); f = sans(tam, "Bold"); w = d.textlength(texto, font=f) + 90
    x1 = -w + suave(k) * (w + 40)
    d.rectangle((x1 - w + w, y, x1 + 0, y + tam + 50), fill=col) if False else d.rectangle((min(40, x1) - w + w if False else 40 - (1 - suave(k)) * w, y, 40 - (1 - suave(k)) * w + w, y + tam + 50), fill=col)
    d.text((40 - (1 - suave(k)) * w + 45, y + 18), texto, font=f, fill=colt)


def titular(L, lineas, y, k, tam=104):
    d = ImageDraw.Draw(L); hh = int(tam * 1.22)
    for i, l in enumerate(lineas):
        kk = suave((k - i * 0.15) / 0.5)
        if kk <= 0: continue
        f = sans(tam, "Bold"); w = d.textlength(l, font=f)
        x = 60 - (1 - kk) * 200
        d.rectangle((x - 20, y + i * hh - 10, x + w + 30, y + i * hh + tam + 18), fill=BLANCO)
        d.text((x, y + i * hh), l, font=f, fill=NAVY)


def sello(L, cx, cy, k):
    if k <= 0: return
    s = 1 + 1.6 * (1 - suave(k / 0.6)); lay = Image.new("RGBA", (520, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, 514, 154), 20, outline=(30, 170, 80), width=10); f = sans(84, "Bold"); w = d.textlength("CONFIRMADO", font=f)
    d.text(((520 - w) / 2, 26), "CONFIRMADO", font=f, fill=(30, 170, 80))
    lay = lay.rotate(-9, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * s * 0.42), int(lay.height * s * 0.42)), Image.LANCZOS)
    a = lay.getchannel("A").point(lambda v: int(v * min(1, k / 0.25))); lay.putalpha(a)
    L.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)


def flash(L, t, t0, dur=0.12):
    if t0 <= t < t0 + dur: return Image.blend(L, Image.new("RGB", (W, H), BLANCO), 0.7 * (1 - (t - t0) / dur))
    return L


def cuadros():
    T = 0
    # 1) ÚLTIMO MOMENTO (0-3.6)
    for i in range(int(3.6 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        s = 1 + 0.25 * (1 - suave(t / 0.35)); f = sans(int(150 * s), "Bold"); tt = "ÚLTIMO"; w = d.textlength(tt, font=f)
        d.rectangle((0, 360, W, 760), fill=ROJO)
        d.text(((W - w) / 2, 380), tt, font=f, fill=BLANCO); tt = "MOMENTO"; w = d.textlength(tt, font=f); d.text(((W - w) / 2, 560), tt, font=f, fill=NAVY)
        titular(L, TITULAR, 880, (t - 0.8) / 1.0, 96)
        marco(L, T + t); yield flash(L, t, 0.0, 0.2)
    T += 3.6
    # 2) requisitos con sello CONFIRMADO (3.6-11.6)
    req = REQ
    for i in range(int(8.0 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        placa(L, 230, "LOS REQUISITOS", t / 0.4, ROJO, 84)
        d.text((60, 400), "Fuentes cercanas confirman:", font=sans(56, "SemiBold"), fill=GRIS)
        for k, (n, txt) in enumerate(req):
            t0 = 0.8 + k * 2.2; kk = suave((t - t0) / 0.4)
            if kk <= 0: continue
            y = 540 + k * 300; x = 60 - (1 - kk) * 900
            d.rounded_rectangle((x, y, x + 960, y + 180), 24, fill=BLANCO)
            d.rectangle((x, y, x + 150, y + 180), fill=ROJO); f = sans(110, "Bold"); w = d.textlength(n, font=f); d.text((x + 75 - w / 2, y + 22), n, font=f, fill=BLANCO)
            d.text((x + 185, y + 52), txt, font=sans(58 if len(txt) > 18 else 66, "Bold"), fill=NAVY)
            sello(L, 905, y + 30, t - t0 - 0.9)
        marco(L, T + t); yield L
    T += 8.0
    # 3) el premio (11.6-17)
    for i in range(int(5.4 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        placa(L, 230, "EL PREMIO", t / 0.4, ROJO, 84)
        k = suave((t - 0.3) / 0.5)
        if k > 0:
            pw = 900; ph = int(pw * PREMIO.height / PREMIO.width); ph = min(ph, 640)
            foto = PREMIO.resize((pw, int(pw * PREMIO.height / PREMIO.width)), Image.LANCZOS).crop((0, 0, pw, ph))
            caja = Image.new("RGB", (pw + 40, ph + 40), BLANCO); caja.paste(foto, (20, 20))
            y = 420 + int((1 - k) * 120); L.paste(caja, (70, y))
        k2 = suave((t - 1.2) / 0.4)
        if k2 > 0:
            y0 = 1130
            d.text((60, y0), "MESA PLEGABLE", font=sans(104, "Bold"), fill=BLANCO)
            d.text((60, y0 + 125), "+ 2 BANCOS", font=sans(104, "Bold"), fill=AMAR)
            d.text((60, y0 + 270), "Pino macizo · 2 m · valuada en $139.900", font=sans(46, "SemiBold"), fill=GRIS)
            d.text((60, y0 + 340), "Sorteo martes 30/12 · Retirás en el showroom", font=sans(46, "SemiBold"), fill=GRIS)
        marco(L, T + t); yield L
    T += 5.4
    # 4) seguiremos informando (16-19.4)
    for i in range(int(3.4 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        logo(L, W // 2, 640, max(20, int(440 * suave(t / 0.4))))
        tt = "Seguiremos informando..."; f = sans(74, "Bold"); w = d.textlength(tt, font=f); d.text(((W - w) / 2, 940), tt, font=f, fill=BLANCO)
        if t > 1.0:
            tt = "Etiquetá a quien"; f = sans(66, "SemiBold"); w = d.textlength(tt, font=f); d.text(((W - w) / 2, 1110), tt, font=f, fill=AMAR)
            tt = "necesita una mesa"; w = d.textlength(tt, font=f); d.text(((W - w) / 2, 1190), tt, font=f, fill=AMAR)
        marco(L, T + t); yield L


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait()
    dur = n / FPS
    MUS = os.path.join(os.path.dirname(B), "tallerfatima", "herramientas", "musica.py")
    subprocess.run([sys.executable, MUS, f"{tmp}/m.wav", str(dur + 0.5), "energico"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(n / FPS, 1))
