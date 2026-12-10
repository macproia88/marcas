"""Reel del Club La Presumida SIN voz: música italiana (musica_trattoria.py) y el texto se va escribiendo en pantalla.
Pedido de Juan, 10/12/2026. Usa la estética del folleto del club (reel_club.py).
Uso: python3 reel_club_texto.py [--cuadros] -> videos/club-texto-v1.mp4
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_club as rc
from reel_club import W, H, FPS, BORDO, TX, CREMA, fondo_club, logo_club, foto_redondeada, icono, serif, sans, centrado
from semana import B, MU

SALIDA = os.path.join(B, "videos", "club-texto-v2.mp4")
CPS = int(os.environ.get("CPS", 20))  # letras por segundo al escribir


def tipeo(d, x_centro, y, texto, fuente, color, t, t0, cursor=True):
    """Escribe 'texto' centrado, letra por letra desde t0. Devuelve el instante en que terminó."""
    n = max(0, min(len(texto), int((t - t0) * CPS)))
    visible = texto[:n]
    ancho = d.textlength(texto, font=fuente)
    x = x_centro - ancho / 2
    d.text((x, y), visible, font=fuente, fill=color)
    if cursor and 0 < n < len(texto) or (cursor and n == len(texto) and t - t0 - len(texto) / CPS < 0.4 and int(t * 4) % 2 == 0):
        cx = x + d.textlength(visible, font=fuente) + 6
        d.line((cx, y + 8, cx, y + fuente.size), fill=color, width=4)
    return t0 + len(texto) / CPS


def aparece(base, capa_fn, t, t0, dur=0.4):
    """Dibuja 'capa_fn' con fundido desde t0."""
    a = max(0.0, min(1.0, (t - t0) / dur))
    if a <= 0: return base
    capa = base.copy(); capa_fn(capa, ImageDraw.Draw(capa))
    return Image.blend(base, capa, a)


# ---------- escenas: (fondo fijo, función que dibuja el texto en el instante t) ----------
def s_apertura():
    L, d = fondo_club(); logo_club(L, W // 2, 420, 520)
    foto_redondeada(L, "fotos/club/pizzas-cajas.png", (120, 1080, W - 120, 1700), 0.45, 0.6)
    def txt(im, t):
        d = ImageDraw.Draw(im)
        f = tipeo(d, W // 2, 750, "Club La Presumida", serif(104, 650), BORDO, t, 0.3)
        return aparece(im, lambda c, dd: (centrado(dd, 885, "El programa de beneficios", sans(44, "Medium"), TX),
                                          centrado(dd, 941, "para nuestros clientes", sans(44, "Medium"), TX)), t, f + 0.1)
    return L, txt, 3.8


def s_paso(n, tipo, l1, l2, sub):
    L, d = fondo_club(); rc.encabezado(L, d, 200)
    centrado(d, 560, "CÓMO TE REGISTRÁS", sans(36, "Bold"), rc.DORADO)
    for k in range(3):
        x = W // 2 - 120 + k * 120
        d.ellipse((x - 26, 614, x + 26, 666), fill=BORDO if k + 1 <= n else (230, 212, 170))
        d.text((x, 640), str(k + 1), font=sans(30, "Bold"), fill=CREMA, anchor="mm")
        if k < 2: d.line((x + 34, 640, x + 86, 640), fill=(230, 212, 170), width=5)
    icono(d, tipo, W // 2, 940)
    centrado(d, 1180, f"Paso {n}", sans(40, "SemiBold"), MU)
    def txt(im, t):
        d = ImageDraw.Draw(im)
        f = tipeo(d, W // 2, 1250, l1, serif(92, 650), BORDO, t, 0.25)
        f = tipeo(d, W // 2, 1350, l2, serif(92, 650), BORDO, t, f + 0.05)
        return aparece(im, lambda c, dd: centrado(dd, 1490, sub, sans(40, "Regular"), TX), t, f + 0.1)
    return L, txt, 4.2 if len(l1 + l2) < 30 else 5.0


def s_paso_ig():
    """Paso 1 desde Instagram: captura del perfil con el link resaltado."""
    L, d = fondo_club(); rc.encabezado(L, d, 200)
    centrado(d, 560, "CÓMO TE REGISTRÁS", sans(36, "Bold"), rc.DORADO)
    centrado(d, 620, "Desde Instagram", sans(40, "SemiBold"), MU)
    cap = Image.open(os.path.join(B, "fotos/club/perfil-ig.png")).convert("RGB")
    cap = cap.crop((0, 40, cap.width, 470))           # foto, nombre, bio y link
    w = W - 180; cap = cap.resize((w, int(cap.height * w / cap.width)), Image.LANCZOS)
    x0, y0 = 90, 720
    sombra = Image.new("RGB", (w + 24, cap.height + 24), (226, 206, 160)); L.paste(sombra, (x0 - 4, y0 + 8))
    L.paste(cap, (x0, y0)); d.rectangle((x0, y0, x0 + w, y0 + cap.height), outline=(220, 200, 160), width=3)
    # resaltar el link (en la captura: x 380-975, y 410-450 sobre 1446 de ancho, recorte desde y=40)
    k = w / 1446
    lx0, ly0, lx1, ly1 = x0 + 370 * k, y0 + (408 - 40) * k, x0 + 985 * k, y0 + (452 - 40) * k
    def txt(im, t):
        d = ImageDraw.Draw(im)
        if t > 0.6:
            a = min(1, (t - 0.6) / 0.4); g = int(6 + 4 * a)
            d.rounded_rectangle((lx0 - 14, ly0 - 10, lx1 + 14, ly1 + 10), 24, outline=BORDO, width=g)
        if t > 1.0:
            ax, ay = lx1 - 60, ly1 + 70
            d.polygon([(ax, ay - 50), (ax - 26, ay - 4), (ax + 26, ay - 4)], fill=BORDO)
            d.rectangle((ax - 9, ay - 6, ax + 9, ay + 40), fill=BORDO)
        f = tipeo(d, W // 2, 1300, "Tocá el link", serif(92, 650), BORDO, t, 1.2)
        f = tipeo(d, W // 2, 1400, "de nuestro perfil", serif(92, 650), BORDO, t, f + 0.05)
        return aparece(im, lambda c, dd: centrado(dd, 1540, "y completá el registro del club", sans(40, "Regular"), TX), t, f + 0.1)
    return L, txt, 5.2


def s_incluye():
    L, d = fondo_club(); rc.encabezado(L, d, 260)
    items = ["Regalo de bienvenida", "Premio en tu 6ª compra", "Hasta 35% off en porciones", "Promos con regalo"]
    def txt(im, t):
        d = ImageDraw.Draw(im)
        f = tipeo(d, W // 2, 700, "¿Qué ganás", serif(96, 650), BORDO, t, 0.2)
        f = tipeo(d, W // 2, 810, "siendo socio?", serif(96, 650), BORDO, t, f + 0.05)
        for k, it in enumerate(items):
            y = 1010 + k * 120
            def capa(c, dd, y=y, it=it):
                dd.ellipse((180, y + 8, 230, y + 58), fill=BORDO); dd.text((205, y + 33), "✓", font=sans(34, "Bold"), fill=CREMA, anchor="mm")
                dd.text((270, y + 33), it, font=sans(48, "Medium"), fill=TX, anchor="lm")
            im = aparece(im, capa, t, f + 0.2 + k * 0.45, 0.3)
        return im
    return L, txt, 5.0


def s_beneficio(foto, etiqueta, l1, l2, sub, fx=0.5, fy=0.5):
    L, d = fondo_club(); rc.encabezado(L, d, 200)
    foto_redondeada(L, foto, (120, 560, W - 120, 1290), fx, fy)
    tw = d.textlength(etiqueta, font=sans(34, "Bold"))
    d.rounded_rectangle((160, 590, 160 + tw + 60, 660), 35, fill=BORDO)
    d.text((190, 625), etiqueta, font=sans(34, "Bold"), fill=CREMA, anchor="lm")
    def txt(im, t):
        d = ImageDraw.Draw(im)
        f = tipeo(d, W // 2, 1350, l1, serif(96, 650), BORDO, t, 0.25)
        f = tipeo(d, W // 2, 1462, l2, serif(96, 650), BORDO, t, f + 0.05)
        return aparece(im, lambda c, dd: centrado(dd, 1610, sub, sans(36, "Regular"), TX), t, f + 0.1)
    return L, txt, 4.3


def s_cierre():
    L, d = fondo_club(); rc.encabezado(L, d, 420)
    def txt(im, t):
        d = ImageDraw.Draw(im)
        f = tipeo(d, W // 2, 860, "Rica, fresca y casera", serif(84, 500, it=True), BORDO, t, 0.2)
        def boton(c, dd):
            dd.rounded_rectangle((170, 1030, W - 170, 1170), 70, fill=BORDO)
            dd.text((W // 2, 1100), "Pedí el QR en caja", font=sans(52, "SemiBold"), fill=CREMA, anchor="mm")
        im = aparece(im, boton, t, f + 0.1)
        return aparece(im, lambda c, dd: (centrado(dd, 1290, "Florida · Beccar", sans(48, "SemiBold"), TX),
                                          centrado(dd, 1380, "WhatsApp Florida 11 6546-4546", sans(36, "Regular"), MU),
                                          centrado(dd, 1436, "WhatsApp Beccar 11 4401-0033", sans(36, "Regular"), MU)), t, f + 0.6)
    return L, txt, 4.6


ESCENAS = [
    s_apertura,
    lambda: s_paso(1, "qr_ig", "Escaneá el QR", "o entrá por Instagram", "En el local o en el link de nuestro perfil"),
    s_paso_ig,
    lambda: s_paso(2, "datos", "Completá", "tus datos", "Es rápido y lo hacés desde el celu"),
    lambda: s_paso(3, "dni", "En cada compra,", "decí tu DNI", "Así tus compras se van sumando"),
    s_incluye,
    lambda: s_beneficio("fotos/redes/cintas-medianas.jpg", "BIENVENIDA", "1 kg de fideos", "de regalo", "en tu primera compra de más de $10.000"),
    lambda: s_beneficio("fotos/redes/noquis-papa.jpg", "PREMIO", "En tu 6ª compra,", "1 kg gratis", "de ñoquis o fideos · compras desde $10.000", 0.6, 0.5),
    lambda: s_beneficio("fotos/redes/raviolones-tres-masas.jpg", "PRECIO DE SOCIO", "Hasta 35% off", "en porciones", "fideos, ravioles, ñoquis, sorrentinos y más"),
    lambda: s_beneficio("fotos/full/DdwM3KKjLVI.jpg", "SOLO SOCIOS", "Promos", "con regalo", "como la lasaña con flan y bebida", 0.5, 0.55),
    s_cierre,
]


# Versión corta (~22 s): escenas y segundos
CORTO = [(0, 2.4), (1, 2.9), (2, 3.6), (4, 2.6), (6, 2.3), (7, 2.3), (8, 2.3), (9, 2.3), (10, 3.0)]


def render(solo_cuadros=False, corto=False):
    global SALIDA
    tmp = tempfile.mkdtemp(); partes = []; total = 0
    lista = [(ESCENAS[i], s) for i, s in CORTO] if corto else [(f, None) for f in ESCENAS]
    if corto: SALIDA = os.path.join(B, "videos", "club-corto-v1.mp4")
    ultimo = len(lista) - 1
    for k, (fn, forzado) in enumerate(lista):
        base, txt, seg = fn(); base = base.convert("RGB"); seg = forzado or seg
        if solo_cuadros:
            txt(base.copy(), seg - 0.3).save(os.path.join(B, "videos", f"txt-cuadro-{k}.jpg"), quality=86); continue
        n = int(seg * FPS); q = f"{tmp}/{k}.tmp.mp4"; total += n / FPS
        fades = ("fade=t=in:st=0:d=0.3," if k else "") + (f"fade=t=out:st={seg-0.7}:d=0.7," if k == ultimo else "")
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-vf", fades + "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", q],
                              stdin=subprocess.PIPE)
        for i in range(n):
            pr.stdin.write(txt(base.copy(), i / FPS).tobytes())
        pr.stdin.close(); pr.wait()
        if pr.returncode: raise SystemExit("ffmpeg falló en escena %d" % k)
        os.rename(q, f"{tmp}/{k}.mp4"); partes.append(f"{tmp}/{k}.mp4")
    if solo_cuadros: return
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/c.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={total-1.5:.2f}:d=1.5", "-shortest", "-movflags", "+faststart",
                    SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(total, 1))


if __name__ == "__main__":
    render("--cuadros" in sys.argv, "--corto" in sys.argv)
