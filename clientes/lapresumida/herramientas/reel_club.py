"""Reel del Club La Presumida con voz en off (pedido de Juan, 10/12/2026).
Escenas en la estética del club: rayas manteca, crema, bordó y dorado (sin fucsia, poco negro).
Las fotos se cambian en ESCENAS a medida que Juan manda material nuevo.
Uso: python3 reel_club.py  -> videos/club-v1.mp4 (sin voz; la voz la pone el robot con voz/pedidos.json)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from semana import (B, CREMA, BORDO, DORADO, TX, MU, serif, sans, medallon, degradado, centrado)
from PIL import ImageEnhance, ImageFilter

W, H, FPS = 1080, 1920, 30
VER = os.environ.get("VER", "v2")
SALIDA = os.path.join(B, "videos", f"club-{VER}.mp4")
TAPA = os.path.join(B, "videos", f"club-{VER}-tapa.jpg")


def cargar(ruta, w, h, fx=0.5, fy=0.5):
    im = Image.open(os.path.join(B, ruta)).convert("RGB")
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Color(im).enhance(1.06); im = ImageEnhance.Contrast(im).enhance(1.04)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))


def fondo_club():
    L = Image.new("RGB", (W, H), (245, 226, 170)); d = ImageDraw.Draw(L)
    for x in range(-H, W, 60):
        d.line((x, 0, x + H, H), fill=(238, 214, 150), width=22)
    d.rounded_rectangle((60, 60, W - 60, H - 60), 44, fill=CREMA)
    return L, d


def encabezado(L, d, y=230):
    medallon(L, W // 2, y, 96)
    centrado(d, y + 140, "La Presumida", serif(92, 600), BORDO)
    centrado(d, y + 238, "CLUB", sans(44, "Bold"), DORADO)


def foto_redondeada(L, ruta, caja, fx=0.5, fy=0.5):
    x0, y0, x1, y1 = caja
    im = cargar(ruta, x1 - x0, y1 - y0, fx, fy)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width, im.height), 34, fill=255)
    L.paste(im, (x0, y0), m)


# ---------- escenas ----------
def e_gancho():
    """Foto a pantalla completa (la tapa) con la pregunta abajo."""
    L = cargar("fotos/club/pizzas-cajas.png", W, H, 0.42, 0.5)
    degradado(L, 900, 1330, BORDO, 0, 240)
    L.paste(Image.new("RGB", (W, H - 1330), BORDO), (0, 1330), Image.new("L", (W, H - 1330), 240))
    d = ImageDraw.Draw(L)
    medallon(L, W // 2, 210, 92)
    centrado(d, 1400, "¿Ya sos parte del", serif(84, 600), CREMA)
    centrado(d, 1500, "Club La Presumida?", serif(104, 650), CREMA)
    centrado(d, 1660, "Florida · Beccar", sans(36), (240, 215, 170))
    return L, True


def e_sumarte():
    L, d = fondo_club(); encabezado(L, d)
    centrado(d, 690, "Sumarte es facilísimo", serif(82, 650), BORDO)
    for i, (n, t1, t2) in enumerate([("1", "Escaneá el QR", "en el local"), ("2", "Al pagar,", "decí tu DNI")]):
        y = 880 + i * 330
        d.rounded_rectangle((140, y, W - 140, y + 270), 34, fill=(255, 250, 240), outline=(230, 212, 170), width=3)
        d.ellipse((190, y + 70, 320, y + 200), fill=BORDO)
        d.text((255, y + 135), n, font=sans(70, "Bold"), fill=CREMA, anchor="mm")
        d.text((370, y + 70), t1, font=serif(70, 650), fill=BORDO)
        d.text((372, y + 160), t2, font=sans(40, "Regular"), fill=TX)
    centrado(d, 1620, "Y listo: ya sumás beneficios", sans(40, "Medium"), MU)
    return L, False


def e_beneficio(ruta, grande1, grande2, chico, fx=0.5, fy=0.5, etiqueta=None):
    L, d = fondo_club(); encabezado(L, d, 200)
    foto_redondeada(L, ruta, (120, 560, W - 120, 1290), fx, fy)
    if etiqueta:
        tw = d.textlength(etiqueta, font=sans(34, "Bold"))
        d.rounded_rectangle((160, 590, 160 + tw + 60, 660), 35, fill=BORDO)
        d.text((190, 625), etiqueta, font=sans(34, "Bold"), fill=CREMA, anchor="lm")
    centrado(d, 1350, grande1, serif(96, 650), BORDO)
    centrado(d, 1462, grande2, serif(96, 650), BORDO)
    centrado(d, 1610, chico, sans(36, "Regular"), TX)
    return L, False


def e_cierre():
    L, d = fondo_club(); encabezado(L, d, 420)
    centrado(d, 860, "Rica, fresca y casera", serif(84, 500, it=True), BORDO)
    d.rounded_rectangle((170, 1030, W - 170, 1170), 70, fill=BORDO)
    d.text((W // 2, 1100), "Pedí el QR en caja", font=sans(52, "SemiBold"), fill=CREMA, anchor="mm")
    centrado(d, 1290, "Florida · Beccar", sans(48, "SemiBold"), TX)
    centrado(d, 1380, "WhatsApp Florida 11 6546-4546", sans(36, "Regular"), MU)
    centrado(d, 1436, "WhatsApp Beccar 11 4401-0033", sans(36, "Regular"), MU)
    return L, False


ESCENAS = [  # (función, segundos)
    (e_gancho, 4.5),
    (e_sumarte, 6.0),
    (lambda: e_beneficio("fotos/full/DfcjDmJIU2H.jpg", "1 kg de fideos", "de regalo",
                         "en tu primera compra de más de $10.000", etiqueta="BIENVENIDA"), 7.0),
    (lambda: e_beneficio("fotos/full/DfFK_35j_z4.jpg", "Cada 6 compras,", "1 kg gratis",
                         "de ñoquis o fideos · compras desde $10.000", 0.5, 0.45, etiqueta="SOCIOS"), 6.0),
    (lambda: e_beneficio("fotos/full/DdwM3KKjLVI.jpg", "Tu precio", "de siempre",
                         "en porciones y lasañas, siendo socio", 0.5, 0.55, etiqueta="PRECIO DE SOCIO"), 5.5),
    (e_cierre, 5.0),
]

def icono(d, tipo, cx, cy, s=150):
    c = BORDO
    if tipo == "qr":
        d.rounded_rectangle((cx - s, cy - s, cx + s, cy + s), 24, fill="white", outline=c, width=6)
        u = s * 2 // 9
        for (i, j) in [(0, 0), (6, 0), (0, 6)]:
            x, y = cx - s + u // 2 + i * u, cy - s + u // 2 + j * u
            d.rectangle((x, y, x + 2 * u, y + 2 * u), outline=c, width=8); d.rectangle((x + u * 2 // 3, y + u * 2 // 3, x + u * 4 // 3, y + u * 4 // 3), fill=c)
        import random; random.seed(3)
        for i in range(9):
            for j in range(9):
                if (i < 3 and j < 3) or (i > 5 and j < 3) or (i < 3 and j > 5): continue
                if random.random() < 0.45:
                    x, y = cx - s + u // 2 + i * u * 8 // 9, cy - s + u // 2 + j * u * 8 // 9
                    d.rectangle((x, y, x + u * 2 // 3, y + u * 2 // 3), fill=c)
    elif tipo == "datos":
        d.rounded_rectangle((cx - 110, cy - s, cx + 110, cy + s), 30, fill="white", outline=c, width=6)
        for k, w in enumerate([150, 120, 150, 90]):
            y = cy - s + 60 + k * 58
            d.rounded_rectangle((cx - 80, y, cx - 80 + w, y + 30), 10, fill=(236, 225, 208))
        d.rounded_rectangle((cx - 80, cy + s - 70, cx + 80, cy + s - 30), 18, fill=c)
    elif tipo == "dni":
        d.rounded_rectangle((cx - s - 40, cy - 100, cx + s + 40, cy + 100), 24, fill="white", outline=c, width=6)
        d.ellipse((cx - s, cy - 55, cx - s + 100, cy + 45), fill=(236, 225, 208))
        d.text((cx + 50, cy - 40), "DNI", font=sans(56, "Bold"), fill=c, anchor="mm")
        for k in range(2): d.rounded_rectangle((cx - 20, cy + 10 + k * 40, cx + 150 - k * 40, cy + 34 + k * 40), 8, fill=(236, 225, 208))


def e_paso(n, tipo, titulo, sub):
    L, d = fondo_club(); encabezado(L, d, 200)
    centrado(d, 560, "CÓMO TE REGISTRÁS", sans(36, "Bold"), DORADO)
    for k in range(3):  # indicador de pasos
        x = W // 2 - 120 + k * 120
        d.ellipse((x - 26, 640 - 26, x + 26, 640 + 26), fill=BORDO if k + 1 <= n else (230, 212, 170))
        d.text((x, 640), str(k + 1), font=sans(30, "Bold"), fill=CREMA, anchor="mm")
        if k < 2: d.line((x + 34, 640, x + 86, 640), fill=(230, 212, 170), width=5)
    icono(d, tipo, W // 2, 940)
    centrado(d, 1180, f"Paso {n}", sans(40, "SemiBold"), MU)
    y = 1250
    for linea in titulo.split("\n"):
        centrado(d, y, linea, serif(92, 650), BORDO); y += 100
    centrado(d, y + 40, sub, sans(40, "Regular"), TX)
    return L, False


def e_incluye():
    L, d = fondo_club(); encabezado(L, d, 260)
    centrado(d, 700, "¿A qué accedés", serif(96, 650), BORDO)
    centrado(d, 810, "como socio?", serif(96, 650), BORDO)
    for k, t in enumerate(["Regalo de bienvenida", "Premio cada 6 compras", "Precio de socio", "Descuentos exclusivos"]):
        y = 1010 + k * 120
        d.ellipse((200, y + 8, 250, y + 58), fill=BORDO); d.text((225, y + 33), "✓", font=sans(34, "Bold"), fill=CREMA, anchor="mm")
        d.text((290, y + 33), t, font=sans(48, "Medium"), fill=TX, anchor="lm")
    return L, False


def e_gancho2():
    L = cargar("fotos/club/pizzas-cajas.png", W, H, 0.42, 0.5)
    degradado(L, 900, 1330, BORDO, 0, 240)
    L.paste(Image.new("RGB", (W, H - 1330), BORDO), (0, 1330), Image.new("L", (W, H - 1330), 240))
    d = ImageDraw.Draw(L); medallon(L, W // 2, 210, 92)
    centrado(d, 1390, "Club La Presumida", serif(110, 650), CREMA)
    centrado(d, 1530, "El programa de beneficios", sans(46, "Medium"), (245, 225, 190))
    centrado(d, 1590, "para nuestros clientes", sans(46, "Medium"), (245, 225, 190))
    return L, True


# (función, texto de la voz para esta escena) -> la duración sale del texto
GUION = [
    (e_gancho2, "Bienvenidos al Club La Presumida, el programa de beneficios para nuestros clientes."),
    (lambda: e_paso(1, "qr", "Escaneá\nel código QR", "Lo encontrás en el mostrador del local"),
     "Registrarte es muy simple. Primero, escaneá el código QR que está en el mostrador."),
    (lambda: e_paso(2, "datos", "Completá\ntus datos", "Es rápido y lo hacés desde el celular"),
     "Después, completá tus datos desde el celular."),
    (lambda: e_paso(3, "dni", "En cada compra,\ndecí tu DNI", "Así se suman tus compras al club"),
     "Y en cada compra, decí tu DNI en caja: así se suman tus compras."),
    (e_incluye, "¿Y a qué accedés como socio?"),
    (lambda: e_beneficio("fotos/full/DfcjDmJIU2H.jpg", "1 kg de fideos", "de regalo",
                         "en tu primera compra de más de $10.000", etiqueta="BIENVENIDA"),
     "En tu primera compra de más de diez mil pesos, te llevás un kilo de fideos de regalo."),
    (lambda: e_beneficio("fotos/full/DfFK_35j_z4.jpg", "Cada 6 compras,", "1 kg gratis",
                         "de ñoquis o fideos · compras desde $10.000", 0.5, 0.45, etiqueta="PREMIO"),
     "Cada seis compras desde diez mil pesos, sumás otro kilo de ñoquis o fideos sin cargo."),
    (lambda: e_beneficio("fotos/full/DdwM3KKjLVI.jpg", "Tu precio", "de socio",
                         "en porciones y lasañas", 0.5, 0.55, etiqueta="PRECIO DE SOCIO"),
     "En porciones y lasañas, mantenés tu precio de socio."),
    (lambda: e_beneficio("fotos/club/ravioles.png", "Descuentos", "exclusivos",
                         "cupones especiales solo para socios", 0.5, 0.5, etiqueta="SOLO SOCIOS"),
     "Y además, recibís descuentos exclusivos para socios."),
    (e_cierre, "Club La Presumida. Florida y Beccar. Rica, fresca y casera."),
]
# Calibrado con el borrador 1: Piper habla ~3,75 palabras/seg con velocidad 0.92 -> ~3,45 con 1.0
VELOCIDAD = 1.05
PPS = 3.75 * 0.92 / VELOCIDAD
# Medido en la v2: con 1.05 la voz completa duró 33,9 s para 113 palabras. Se reparte ese tiempo según las
# palabras de cada escena, más 0,4 s de entrada de la voz y 1,4 s de cierre.
VOZ_SEG = 33.9 * VELOCIDAD / 1.05
_pal = [len(t.split()) for _, t in GUION]
ESCENAS = [(fn, round(VOZ_SEG * n / sum(_pal) + (0.4 if i == 0 else 0) + (1.4 if i == len(GUION) - 1 else 0), 2))
           for i, ((fn, _), n) in enumerate(zip(GUION, _pal))]
TEXTO_VOZ = " ".join(t for _, t in GUION)


def render(solo_cuadros=False):
    tmp = tempfile.mkdtemp(); partes = []
    for k, (fn, seg) in enumerate(ESCENAS):
        img, es_foto = fn()
        p = f"{tmp}/{k}.png"; img.save(p)
        if solo_cuadros:
            img.save(os.path.join(B, "videos", f"cuadro-{k}.jpg"), quality=88); continue
        n = int(seg * FPS); q = f"{tmp}/{k}.tmp.mp4"
        # zoom lento en todas; fundido de entrada corto (salvo la primera) y de salida en la última
        fades = (f",fade=t=in:st=0:d=0.35" if k else "") + (f",fade=t=out:st={seg-0.6}:d=0.6" if k == len(ESCENAS) - 1 else "")
        vf = (f"scale={W*2}:{H*2},zoompan=z='1+{0.0010 if es_foto else 0.0004}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},format=yuv420p{fades}")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", vf, "-frames:v", str(n),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", q], check=True)
        os.rename(q, f"{tmp}/{k}.mp4"); partes.append(f"{tmp}/{k}.mp4")
        if k == 0: img.convert("RGB").save(TAPA, quality=88)
    if solo_cuadros: return
    total = sum(s for _, s in ESCENAS)
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/c.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", str(total)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-af", f"afade=t=out:st={total-1.5}:d=1.5", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA)
    print("ok", SALIDA, f"{total}s")


if __name__ == "__main__":
    render(solo_cuadros="--cuadros" in sys.argv)
