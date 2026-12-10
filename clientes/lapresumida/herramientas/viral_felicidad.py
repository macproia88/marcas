"""Reel formato viral "El dinero no puede comprar la felicidad... pero sí pastas caseras" (pedido de Juan, 10/12/2026).
Gancho escrito en pantalla + cortes rápidos de producto con fotos de REDES + cierre de marca. Música italiana.
Uso: python3 viral_felicidad.py -> videos/viral-felicidad-v1.mp4
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, W, H, FPS
from semana import B, serif, sans, centrado
from navidad import logo_lp

SALIDA = os.path.join(B, "videos", "viral-felicidad-v1.mp4")
CREMA, DORADO, OSCURO = (250, 243, 230), (214, 178, 106), (40, 28, 22)
FOTOS = ["fotos/redes/cintas-medianas.jpg", "fotos/redes/ravioles-tricolor.jpg", "fotos/redes/raviolones-tres-masas.jpg",
         "fotos/redes/raviolon-salmon-corte.jpg", "fotos/redes/noquis-papa.jpg", "fotos/redes/tortelletis.jpg",
         "fotos/full/DdwM3KKjLVI.jpg"]


def con_sombra(base, dibujar):
    capa = Image.new("RGBA", base.size, (0, 0, 0, 0)); dibujar(ImageDraw.Draw(capa), (0, 0, 0, 200))
    capa = capa.filter(ImageFilter.GaussianBlur(10)); base.paste(capa, (0, 0), capa)
    dibujar(ImageDraw.Draw(base), CREMA)


def oscurecer(im, a=0.35):
    return Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), a)


def escribir(d, texto, y, f, color, n):
    for i, linea in enumerate(texto.split("\n")):
        vis = linea[:max(0, n)]; n -= len(linea)
        d.text((W // 2 - d.textlength(linea, font=f) / 2, y + i * int(f.size * 1.08)), vis, font=f, fill=color)


GANCHO = "El dinero no puede\ncomprar la felicidad..."
REMATE = "pero sí\npastas caseras"


def cuadros():
    fondo = oscurecer(cargar(FOTOS[0], W, H), 0.38)
    f1, f2 = serif(104, 600), serif(140, 650, it=True)
    t_g = 2.6  # segundos escribiendo el gancho
    for i in range(int(3.4 * FPS)):  # 1) gancho escribiéndose
        im = fondo.copy(); n = int(len(GANCHO.replace("\n", "")) * min(1, (i / FPS) / t_g))
        con_sombra(im, lambda d, c: escribir(d, GANCHO, 760, f1, c, n)); yield im
    pre = [oscurecer(cargar(p, W, H), 0.25) for p in FOTOS[1:]]
    for k, ph in enumerate(pre):  # 2) cortes rápidos con el remate fijo
        for i in range(int(0.62 * FPS)):
            z = 1 + 0.06 * i / (0.62 * FPS)
            im = ph.resize((int(W * z), int(H * z))).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
            con_sombra(im, lambda d, c: escribir(d, REMATE, 1240, f2, c if k else c, 99)); yield im
    cierre = Image.new("RGB", (W, H), OSCURO); d = ImageDraw.Draw(cierre)
    logo_lp(cierre, W // 2, 700, 150)
    centrado(d, 920, "La Presumida", serif(120, 600), CREMA)
    centrado(d, 1070, "Rica, fresca y casera", serif(70, 500, it=True), DORADO)
    centrado(d, 1220, "Florida · Beccar", sans(46, "SemiBold"), CREMA)
    for i in range(int(2.6 * FPS)):
        a = min(1, i / 8); yield Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), cierre, a)


def render():
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros():
        pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait()
    total = n / FPS
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-af", f"afade=t=out:st={total-1.2:.2f}:d=1.2", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(total, 1))


if __name__ == "__main__":
    render()
