"""Reel "¿Quién corta más rápido?" con el video de los pasteros cortando sorrentinos (IMG_6664.MOV, Drive REDES).
El video original pesa 76 MB y no va al repo: se pasa la ruta. Uso: python3 duelo.py /ruta/IMG_6664.MOV
-> videos/duelo-pasteros.mp4 (+ -mudo, -portada)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import W, H, FPS, BORDO as TERRA, MOSTAZA, CREMA, TX
from semana import B, serif, sans
from viral_serie import texto, cierre

SRC = sys.argv[1]
PAZ = os.environ.get("LP_MARCA") == "paz"
SALIDA = os.path.join(B, "videos", "duelo-pasteros-paz.mp4" if PAZ else "duelo-pasteros.mp4")
if PAZ:
    TERRA = (28, 45, 110); ROJO = (210, 32, 40); MOSTAZA = (40, 150, 215); CREMA = (255, 255, 255)
    import viral_serie as _vs
    _vs.CREMA, _vs.MOSTAZA = (255, 255, 255), (40, 150, 215)

    def cierre():
        L = Image.new("RGB", (W, H), (214, 232, 248)); d = ImageDraw.Draw(L)
        d.rounded_rectangle((60, 60, W - 60, H - 60), 60, fill=(255, 255, 255), outline=(28, 45, 110), width=8)
        lg = Image.open(os.path.join(B, "herramientas", "logo_paz_club.png")).convert("RGB").resize((560, 560), Image.LANCZOS)
        m = Image.new("L", (560, 560), 0); ImageDraw.Draw(m).ellipse((2, 2, 557, 557), fill=255); L.paste(lg, (W // 2 - 280, 360), m)
        def c(t, y, f, col):
            w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)
        c("Pastas Paz", 990, serif(120, 700), TERRA)
        c("El clásico de Olivos hace 25 años", 1150, serif(64, 500, it=True), TX)
        f = sans(46, "SemiBold"); t = "Olivos · Gutiérrez 1186"; w = d.textlength(t, font=f)
        d.rounded_rectangle(((W - w) / 2 - 60, 1290, (W + w) / 2 + 60, 1390), 50, fill=TERRA); d.text(((W - w) / 2, 1312), t, font=f, fill=(255, 255, 255))
        return L.convert("RGB")
# (desde, hasta, velocidad, función de textos)
def t_intro(d, i, n, s):
    texto(d, "Duelo en Pastas Paz" if PAZ else "Duelo en La Presumida", 260, serif(96, 700), TERRA)
    if i > 0.8 * FPS: texto(d, "¿Quién corta más rápido?", 1560, serif(86, 650, it=True), TERRA)
def reloj(d, s, ronda):
    texto(d, f"Ronda {ronda}", 200, serif(90, 700), TERRA)
    f = sans(120, "SemiBold"); txt = f"{int(s)//60:02d}:{int(s)%60:02d},{int((s%1)*100):02d}"
    dr = ImageDraw.Draw(d); w = dr.textlength(txt, font=f)
    dr.rounded_rectangle((W/2 - w/2 - 50, 1580, W/2 + w/2 + 50, 1760), 50, fill=ROJO if PAZ else TERRA, outline=MOSTAZA, width=8)
    dr.text((W/2 - w/2, 1600), txt, font=f, fill=CREMA)
TRAMOS = [(1.5, 5.5, 1.0, lambda d, i, n, s: t_intro(d, i, n, s)),
          (13.0, 25.0, 2.0, lambda d, i, n, s: reloj(d, s, 1)),
          (36.0, 50.0, 2.0, lambda d, i, n, s: reloj(d, s, 2))]


def tramo(desde, hasta, vel):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(desde), "-t", str(hasta - desde), "-i", SRC,
                          "-vf", f"setpts=PTS/{vel},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                          "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield Image.frombytes("RGB", (W, H), b)


def cuadros():
    for desde, hasta, vel, fx in TRAMOS:
        fr = list(tramo(desde, hasta, vel)); n = len(fr)
        for i, im in enumerate(fr):
            fx(im, i, n, (i / FPS) * vel); yield im
    ult = im.copy()
    for i in range(int(2.6 * FPS)):
        im = ult.copy(); texto(im, "¿Quién ganó?", 700, serif(130, 700), TERRA)
        texto(im, "Votá en comentarios:\nRonda 1 o Ronda 2", 980, serif(84, 650, it=True), TX); yield im
    c = cierre()
    for i in range(int(2.2 * FPS)): yield Image.blend(Image.new("RGB", (W, H), (255, 255, 255) if PAZ else CREMA), c, min(1, i / 8))


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait(); total = n / FPS
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-af", f"afade=t=out:st={total-1.2:.2f}:d=1.2", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SALIDA, "-map", "0:v", "-c:v", "copy", "-an", SALIDA.replace(".mp4", "-mudo.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", SALIDA, "-frames:v", "1", "-q:v", "2", SALIDA.replace(".mp4", "-portada.jpg")], check=True)
    print("ok", SALIDA, round(total, 1))
