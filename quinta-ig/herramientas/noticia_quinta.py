"""Reel noticiero "ÚLTIMO MOMENTO" para Quinta El Florido (copia del formato del sorteo de Paz). Uso: python3 noticia_quinta.py"""
import os, sys, math, subprocess, tempfile, datetime
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
FU = os.path.join(B, "alertas", "fuentes")
_F = {}
def sans(s, n="Bold"):
    k = (s, "Regular" if n in ("Regular", "Light", "Medium") else "Bold")
    if k not in _F: _F[k] = ImageFont.truetype(os.path.join(FU, f"Poppins-{k[1]}.ttf"), s)
    return _F[k]
W, H, FPS = 1080, 1920, 30
ROJO, BLANCO, AMAR, NAVY, NAVY2, GRIS = (214, 24, 36), (255, 255, 255), (255, 206, 40), (10, 20, 48), (22, 40, 86), (200, 208, 225)
CINTA = "VACACIONES EN ENERO · QUINTA EL FLORIDO · GENERAL RODRÍGUEZ · PILETA, PARQUE Y QUINCHO · DE DÍA O PARA QUEDARSE A DORMIR · ESCRIBINOS POR MENSAJE · "
LOGO = ("img", os.path.join(B, "fotos-limpias", "limpia-10.jpg")); SALIDA = os.path.join(B, "videos", "reel-noticia-enero.mp4")
TITULAR = ["Confirman enero", "con pileta en", "General Rodríguez"]
REQ = [("1", "Escribinos por mensaje"), ("2", "Elegí tu fecha"), ("3", "Traé la malla")]
GRANDE = "ENERO"
HORAS = [("DE DÍA", "10 A 19 H"), ("A DORMIR", "CASA")]
REMATE = "¡Escribinos y es tuya!"


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def _estudio():
    g = Image.new("RGB", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)))
    luz = Image.new("RGB", (W, H), (0, 0, 0)); ld = ImageDraw.Draw(luz)
    for x, y, r, c in ((180, 300, 160, (40, 90, 200)), (900, 420, 200, (200, 40, 60)), (540, 1500, 260, (30, 70, 160)), (120, 1200, 120, (230, 200, 120)), (960, 1150, 140, (60, 120, 230))):
        ld.ellipse((x - r, y - r, x + r, y + r), fill=c)
    luz = luz.filter(ImageFilter.GaussianBlur(90))
    g = Image.blend(g, Image.eval(luz, lambda v: v), 0.35)
    d = ImageDraw.Draw(g)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(255, 255, 255), width=1)
    return Image.blend(g, Image.new("RGB", (W, H), NAVY), 0.25)
ESTUDIO = _estudio()


def logo(L, cx, cy, d):
    if LOGO[0] == "img":
        _im = Image.open(LOGO[1]).convert("RGB"); _m = min(_im.size); _cy = int(_im.height * 0.62); _y0 = max(0, min(_im.height - _m, _cy - _m // 2)); _im = _im.crop(((_im.width - _m) // 2, _y0, (_im.width + _m) // 2, _y0 + _m)); lg = _im.resize((d, d), Image.LANCZOS); m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((2, 2, d - 3, d - 3), fill=255)
        L.paste(lg, (cx - d // 2, cy - d // 2), m)
    else:
        from reel_club import logo_club
        logo_club(L, cx, cy, d)


def marco(L, t):
    d = ImageDraw.Draw(L)
    # EN VIVO + hora
    if int(t * 2) % 2 == 0: d.ellipse((60, 92, 96, 128), fill=ROJO)
    d.text((112, 84), "EN VIVO", font=sans(46, "Bold"), fill=BLANCO)
    hora = (datetime.datetime(2026, 12, 14, 12, 0) + datetime.timedelta(seconds=int(t))).strftime("%H:%M")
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
    d = ImageDraw.Draw(L); hh = int(tam * 1.42)
    for i, l in enumerate(lineas):
        kk = suave((k - i * 0.15) / 0.5)
        if kk <= 0: continue
        f = sans(tam, "Bold"); w = d.textlength(l, font=f)
        x = 60 - (1 - kk) * 200
        d.rectangle((x - 20, y + i * hh - 10, x + w + 30, y + i * hh + int(tam * 1.3)), fill=BLANCO)
        d.text((x, y + i * hh), l, font=f, fill=NAVY)


def sello(L, cx, cy, k):
    if k <= 0: return
    s = 1 + 1.6 * (1 - suave(k / 0.6)); lay = Image.new("RGBA", (520, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, 514, 154), 20, outline=(30, 170, 80), width=10); f = sans(68, "Bold"); w = d.textlength("CONFIRMADO", font=f)
    d.text(((520 - w) / 2, 34), "CONFIRMADO", font=f, fill=(30, 170, 80))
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
        d.text(((W - w) / 2, 380), tt, font=f, fill=BLANCO); tt = "MOMENTO"; w = d.textlength(tt, font=f); d.text(((W - w) / 2, 560), tt, font=f, fill=AMAR)
        titular(L, TITULAR, 880, (t - 0.8) / 1.0, 88)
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
            d.text((x + 185, y + 52), txt, font=sans(58, "Bold"), fill=NAVY)
            sello(L, 905, y + 30, t - t0 - 0.9)
        marco(L, T + t); yield L
    T += 8.0
    # 3) cuándo y dónde (11.6-16)
    for i in range(int(4.4 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        placa(L, 230, "¿CUÁNDO Y DÓNDE?", t / 0.4, ROJO, 84)
        f = sans(170, "Bold"); tt = GRANDE; w = d.textlength(tt, font=f); k = suave((t - 0.3) / 0.4)
        if k > 0: d.text(((W - w) / 2, 430 - (1 - k) * 60), tt, font=f, fill=AMAR)
        for j, (lugar, hora) in enumerate(HORAS):
            kk = suave((t - 0.9 - j * 0.5) / 0.4)
            if kk <= 0: continue
            y = 720 + j * 260; x = 60 + (1 - kk) * 1000
            d.rounded_rectangle((x, y, x + 960, y + 210), 26, fill=BLANCO)
            d.text((x + 50, y + 60), lugar, font=sans(80, "Bold"), fill=NAVY)
            f2 = sans(78, "Bold"); w2 = d.textlength(hora, font=f2); d.rounded_rectangle((x + 960 - w2 - 90, y + 20, x + 940, y + 190), 20, fill=ROJO); d.text((x + 960 - w2 - 55, y + 52), hora, font=f2, fill=BLANCO)
        if t > 2.2:
            tt = REMATE; f3 = sans(70, "Bold"); w3 = d.textlength(tt, font=f3)
            d.text(((W - w3) / 2, 1280), tt, font=f3, fill=BLANCO if int(t * 4) % 2 else AMAR)
        marco(L, T + t); yield L
    T += 4.4
    # 4) seguiremos informando (16-19.4)
    for i in range(int(3.4 * FPS)):
        t = i / FPS; L = ESTUDIO.copy(); d = ImageDraw.Draw(L)
        logo(L, W // 2, 620, max(20, int(440 * suave(t / 0.4))))
        tt = "@quintaelflorido"; f = sans(62, "Bold"); w = d.textlength(tt, font=f); d.text(((W - w) / 2, 870), tt, font=f, fill=AMAR)
        tt = "Seguiremos informando..."; f = sans(70, "Bold"); w = d.textlength(tt, font=f); d.text(((W - w) / 2, 980), tt, font=f, fill=BLANCO)
        if t > 1.0:
            tt = "Etiquetá a quien"; f = sans(66, "SemiBold"); w = d.textlength(tt, font=f); d.text(((W - w) / 2, 1130), tt, font=f, fill=BLANCO)
            tt = "tiene que enterarse"; w = d.textlength(tt, font=f); d.text(((W - w) / 2, 1210), tt, font=f, fill=BLANCO)
        marco(L, T + t); yield L


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-c", "copy", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(n / FPS, 1))
