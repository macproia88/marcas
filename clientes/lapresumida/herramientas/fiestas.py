"""Reels de fiestas para La Presumida (pedido de Juan, 10/12/2026), copiando formatos virales de Navidad en IG:
"Las fiestas en Argentina son algo así" (lista con fotos), "Menú navideño resuelto" y el meme de no querer cocinar el 24.
Estética del club (rayas mostaza, crema, terracota, logo del club), sin verde ni negro.
Uso: python3 fiestas.py [clave ...] -> videos/fiestas-<clave>.mp4 y -mudo.mp4
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, logo_club, fondo_club, W, H, FPS, BORDO as TERRA, TX, MOSTAZA
from semana import B, serif, sans, centrado
from viral_serie import texto, tenir, CREMA

DORADO = (205, 160, 70)
F = {"matambre": "fotos/full/DVJPy50iG09.jpg", "ravioles": "fotos/redes/ravioles-tricolor.jpg", "lasana": "fotos/full/DdwM3KKjLVI.jpg",
     "raviolones": "fotos/redes/raviolones-tres-masas.jpg", "cintas": "fotos/redes/cintas-medianas.jpg", "salmon": "fotos/redes/raviolon-salmon-corte.jpg",
     "noquis": "fotos/redes/noquis-papa.jpg", "brindis": "fotos/full/DSpoPoKiIBV.jpg"}

SERIE = {
    "argentina": ("Las fiestas en Argentina\nson algo así:", [("24 a la noche", "Matambre relleno", "matambre", (0.5, 0.45)),
                                                             ("25 al mediodía", "Ravioles con tuco", "ravioles", (0.5, 0.5)),
                                                             ("26", "Recalentado de lasaña", "lasana", (0.5, 0.5))],
                  "Todo, en La Presumida"),
    "menu": ("Tu menú de fiestas,\nresuelto:", [("Para picar", "Matambre relleno", "matambre", (0.5, 0.45)),
                                              ("Principal", "Raviolones caseros", "raviolones", (0.5, 0.5)),
                                              ("El 25", "Lasaña al horno", "lasana", (0.5, 0.5))],
             "Encargalo con tiempo"),
    "nadie": ("Nadie quiere cocinar\nel 24 con 35°...", [("", "Por eso", "cintas", (0.5, 0.5)), ("", "existe", "salmon", (0.5, 0.5)),
                                                         ("", "La Presumida", "matambre", (0.5, 0.45))],
              "Encargá tu mesa de fiestas"),
}


def estrellas(d, cx, y, s=18, color=DORADO):
    for dx in (-70, 0, 70):
        r = s if dx else s * 1.4
        x = cx + dx
        d.polygon([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
                   (x - r, y), (x - r * .3, y - r * .3)], fill=color)


def cierre(frase):
    L, d = fondo_club(); logo_club(L, W // 2, 600, 560)
    estrellas(d, W // 2, 935)
    centrado(d, 990, frase, serif(92 if len(frase) < 22 else 76, 650), TERRA)
    centrado(d, 1130, "Navidad y Año Nuevo", serif(64, 500, it=True), TX)
    d.rounded_rectangle((230, 1270, W - 230, 1370), 50, fill=MOSTAZA)
    d.text((W // 2, 1320), "Florida · Beccar", font=sans(46, "SemiBold"), fill=TX, anchor="mm")
    return L.convert("RGB")


def item(etq, titulo, foto, pos, k):
    L = tenir(cargar(F[foto], W, H, *pos), 0.3)
    d = ImageDraw.Draw(L)
    if etq:
        tw = d.textlength(etq.upper(), font=sans(40, "Bold"))
        d.rounded_rectangle((W // 2 - tw / 2 - 40, 1130, W // 2 + tw / 2 + 40, 1205), 38, fill=MOSTAZA)
        d.text((W // 2, 1168), etq.upper(), font=sans(40, "Bold"), fill=TX, anchor="mm")
    return L


def cuadros(clave):
    gancho, items, frase = SERIE[clave]
    base = tenir(cargar(F["raviolones"] if clave == "argentina" else F["noquis"] if clave == "menu" else F["cintas"], W, H), 0.3)
    f1 = serif(96, 600); total = len(gancho.replace("\n", "")); tg = min(2.4, total / 18)
    for i in range(int((tg + 0.8) * FPS)):
        im = base.copy(); texto(im, gancho, 780, f1, TERRA, int(total * min(1, i / FPS / tg))); yield im
    for k, (etq, tit, foto, pos) in enumerate(items):
        fondo = item(etq, tit, foto, pos, k); dur = 1.5 if clave != "nadie" else 0.9
        for i in range(int(dur * FPS)):
            z = 1 + 0.05 * i / (dur * FPS); ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
            im = fondo.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
            n = int(len(tit) * min(1, i / FPS / 0.5))
            texto(im, tit, 1240, serif(110 if len(tit) < 18 else 92, 650, it=True), TERRA, n); yield im
    c = cierre(frase)
    for i in range(int(2.8 * FPS)):
        yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


def render(clave):
    salida = os.path.join(B, "videos", f"fiestas-{clave}.mp4"); tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(clave): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait(); total = n / FPS
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-af", f"afade=t=out:st={total-1.2:.2f}:d=1.2", "-shortest", "-movflags", "+faststart", salida + ".tmp.mp4"], check=True)
    os.rename(salida + ".tmp.mp4", salida)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", salida, "-map", "0:v", "-c:v", "copy", "-an", salida.replace(".mp4", "-mudo.mp4")], check=True)
    p = tenir(cargar(F[SERIE[clave][1][0][2]], W, H), 0.3); texto(p, SERIE[clave][0], 760, serif(96, 600), TERRA)
    p.save(salida.replace(".mp4", "-portada.jpg"), quality=92)
    print("ok", salida, round(total, 1))


if __name__ == "__main__":
    for c in (sys.argv[1:] or SERIE): render(c)
