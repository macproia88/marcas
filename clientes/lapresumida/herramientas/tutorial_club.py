"""Tutorial del Club La Presumida con pantallas reales: Instagram -> link -> registro en ALAX -> cupón -> DNI en caja.
Pedido de Juan, 10/12/2026. Sin voz, música italiana, texto que se escribe. Capturas en fotos/club/ (sin datos personales).
Uso: python3 tutorial_club.py -> videos/tutorial-club-v1.mp4 (+ -mudo)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("CPS", "30")
import reel_club as rc
from reel_club import W, H, FPS, BORDO, TX, CREMA, fondo_club, logo_club, foto_redondeada, serif, sans, centrado
from reel_club_texto import tipeo, aparece
from semana import B, MU

SALIDA = os.path.join(B, "videos", "tutorial-club-v1.mp4")


def pantalla(L, ruta, recorte, marcas, y0=640, alto_max=760):
    """Pega una captura recortada como 'pantalla' y devuelve las cajas a resaltar en coordenadas del video."""
    im = Image.open(os.path.join(B, ruta)).convert("RGB").crop(recorte)
    w = W - 160; k = w / im.width
    if im.height * k > alto_max: k = alto_max / im.height; w = int(im.width * k)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x0 = (W - im.width) // 2
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0 - 14, y0 - 14, x0 + im.width + 14, y0 + im.height + 14), 30, fill="white", outline=(225, 205, 160), width=4)
    L.paste(im, (x0, y0))
    return [(x0 + (a - recorte[0]) * k, y0 + (b - recorte[1]) * k, x0 + (c - recorte[0]) * k, y0 + (e - recorte[1]) * k)
            for a, b, c, e in marcas], y0 + im.height


def escena_paso(n, etiqueta, ruta, recorte, marcas, l1, l2, seg=3.6):
    L, d = fondo_club(); logo_club(L, W // 2, 250, 260)
    d.rounded_rectangle((W // 2 - 190, 400, W // 2 + 190, 495), 48, fill=BORDO)
    d.text((W // 2, 447), f"PASO {n}", font=sans(58, "Bold"), fill=CREMA, anchor="mm")
    centrado(d, 515, etiqueta, sans(54, "SemiBold"), MU)
    cajas, fondo_y = pantalla(L, ruta, recorte, marcas)
    ty = max(fondo_y + 70, 1440)
    def txt(im, t):
        dd = ImageDraw.Draw(im)
        if t > 0.5:
            g = 7 + int(3 * ((t * 3) % 1 > 0.5))
            for c in cajas: dd.rounded_rectangle((c[0] - 12, c[1] - 10, c[2] + 12, c[3] + 10), 18, outline=BORDO, width=g)
        f = tipeo(dd, W // 2, ty, l1, serif(min(116, int(1900 / max(1, len(l1)))), 650), BORDO, t, 0.3)
        tipeo(dd, W // 2, ty + 135, l2, serif(min(116, int(1900 / max(1, len(l2)))), 650), BORDO, t, f + 0.05)
        return im
    return L, txt, seg


def e_inicio():
    L, d = fondo_club(); logo_club(L, W // 2, 560, 520)
    foto_redondeada(L, "fotos/redes/cintas-medianas.jpg", (140, 1270, W - 140, 1680))
    def txt(im, t):
        dd = ImageDraw.Draw(im)
        f = tipeo(dd, W // 2, 880, "Sumate al Club", serif(130, 650), BORDO, t, 0.2)
        return aparece(im, lambda c, x: centrado(x, 1030, "paso a paso, desde el celu", sans(64, "Medium"), TX), t, f)
    return L, txt, 2.8


def e_final():
    L = rc.cargar("fotos/full/DdwM3KKjLVI.jpg", W, H, 0.5, 0.5)
    ov = Image.new("RGB", (W, H), (40, 28, 22)); L = Image.blend(L, ov, 0.45); d = ImageDraw.Draw(L)
    logo_club(L, W // 2, 420, 330)
    def txt(im, t):
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((W // 2 - 190, 620, W // 2 + 190, 715), 48, fill=CREMA)
        dd.text((W // 2, 667), "PASO 6", font=sans(58, "Bold"), fill=BORDO, anchor="mm")
        f = tipeo(dd, W // 2, 790, "En el local,", serif(120, 650), CREMA, t, 0.3)
        f = tipeo(dd, W // 2, 920, "decí tu DNI", serif(120, 650), CREMA, t, f + 0.05)
        f = tipeo(dd, W // 2, 1130, "¡y a disfrutar!", serif(136, 650, it=True), (240, 205, 130), t, f + 0.3)
        return aparece(im, lambda c, x: (centrado(x, 1370, "Florida · Beccar", sans(62, "SemiBold"), CREMA),
                                         centrado(x, 1460, "Rica, fresca y casera", sans(52, "Regular"), CREMA)), t, f + 0.2)
    return L, txt, 4.2


ESCENAS = [
    e_inicio,
    lambda: escena_paso(1, "Desde Instagram", "fotos/club/perfil-ig.png", (360, 30, 1040, 470), [(370, 408, 985, 452)],
                        "Entrá al perfil", "y tocá el link"),
    lambda: escena_paso(2, "Elegí el enlace", "fotos/club/ig-enlaces.png", (0, 0, 1161, 401), [(20, 125, 1130, 240)],
                        "Tocá", "\"La Presumida Club\""),
    lambda: escena_paso(3, "En la página del club", "fotos/club/alax-login.jpg", (420, 100, 1095, 620), [(690, 553, 822, 603)],
                        "Tocá", "\"Registrate\""),
    lambda: escena_paso(4, "Tus datos", "fotos/club/alax-registro.jpg", (420, 100, 1095, 730), [(429, 231, 1083, 598), (429, 676, 1083, 722)],
                        "Completá tus datos", "y confirmá", 4.0),
    lambda: escena_paso(5, "Tus beneficios", "fotos/club/alax-landing.jpg", (565, 345, 945, 700), [(752, 660, 935, 690)],
                        "Elegí tu cupón y", "tocá \"Activar cupón\"", 3.8),
    e_final,
]


ESC = 1.0


def render():
    global SALIDA
    tmp = tempfile.mkdtemp(); partes = []; total = 0
    for k, fn in enumerate(ESCENAS):
        base, txt, seg = fn(); base = base.convert("RGB"); n = int(seg * ESC * FPS); total += n / FPS
        fades = ("fade=t=in:st=0:d=0.25," if k else "") + (f"fade=t=out:st={seg-0.6}:d=0.6," if k == len(ESCENAS) - 1 else "")
        q = f"{tmp}/{k}.tmp.mp4"
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-vf", fades + "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", q], stdin=subprocess.PIPE)
        for i in range(n): pr.stdin.write(txt(base.copy(), i / FPS / ESC).tobytes())
        pr.stdin.close(); pr.wait(); os.rename(q, f"{tmp}/{k}.mp4"); partes.append(f"{tmp}/{k}.mp4")
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/c.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-af", f"afade=t=out:st={total-1.2:.2f}:d=1.2", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SALIDA, "-map", "0:v", "-c:v", "copy", "-an", SALIDA.replace(".mp4", "-mudo.mp4")], check=True)
    print("ok", SALIDA, round(total, 1))


if __name__ == "__main__":
    if "--corto" in sys.argv: ESC = 0.57; SALIDA = SALIDA.replace("tutorial-club-v1", "tutorial-club-corto")
    if "--grande" in sys.argv: SALIDA = SALIDA.replace("tutorial-club-v1", "tutorial-club-v2").replace("tutorial-club-corto", "tutorial-club-corto-v2")
    if "--cuadros" in sys.argv:
        for k, fn in enumerate(ESCENAS):
            L, txt, s = fn(); txt(L.convert("RGB"), s - 0.1).save(f"/tmp/cx/tut-{k}.jpg", quality=80)
    else:
        render()
