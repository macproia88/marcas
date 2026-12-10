"""Serie de reels formato viral para La Presumida (pedido de Juan, 10/12/2026).
Formato que le gustó: frase gancho que se escribe + remate sobre cortes rápidos de producto + cierre con el logo del club.
Estética pedida: más femenina, sin verde ni negro: el fondo del club (rayas mostaza + tarjeta crema) y el logo del club.
Ganchos inspirados en reels de pastas que funcionan en IG ("¿otra vez pasta?", "con este calor...", "que sea domingo").
Uso: python3 viral_serie.py [clave ...] -> videos/viral-<clave>.mp4 y -mudo.mp4
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, logo_club, fondo_club, W, H, FPS, BORDO as TERRA, TX, MOSTAZA
from semana import B, serif, sans, centrado

VERDE, VERDE2 = (76, 90, 46), (58, 70, 34)
AMARILLO, CREMA = (232, 182, 72), (252, 246, 232)

SERIE = {
    "dinero": ("El dinero no puede\ncomprar la felicidad...", "pero sí\npastas caseras",
               ["plato-noquis-tuco", "plancha-blanca", "raviolon-jamon-ricota", "plato-ravioles-verdes", "cintas-nido", "raviolon-verdura"]),
    "otravez": ("Cuando me preguntan:\n¿otra vez pasta?", "Sí. Y mañana\ntambién.",
                ["plato-ravioles-tuco", "noquis-espinaca", "salmon-entero", "ravioles-huevo", "plato-ravioles-verdes-arriba", "plancha-verde"]),
    "calor": ("Con este calor...\n¿vas a comer pastas?", "Obvio.\nFrescas y caseras.",
              ["plato-ravioles-verdes", "raviolon-masa-verde", "cintas-nido", "plancha-blanca", "plato-noquis-tuco", "raviolon-jamon-ricota"]),
    "domingo": ("Que sea domingo...", "un miércoles\ncualquiera",
                ["plato-ravioles-tuco-2", "ravioles-huevo", "raviolon-verdura", "plato-ravioles-verdes-arriba", "salmon-entero", "noquis-espinaca"]),
    "mucha": ("Cuando te dicen que\nestás comiendo mucha pasta...", "¿Mucha?\nNo existe.",
              ["plato-ravioles-tuco-3", "plancha-verde", "raviolon-jamon-ricota", "cintas-nido", "plato-noquis-tuco", "raviolon-masa-verde"]),
    "diciembre": ("Diciembre: mil reuniones\ny cero ganas de cocinar", "Pastas frescas,\nlistas en minutos.",
                  ["plato-ravioles-verdes-arriba", "plancha-blanca", "plato-ravioles-tuco", "raviolon-verdura", "ravioles-huevo", "salmon-entero"]),
    "bolsa": ("Venías por un kilo\nde fideos...", "y saliste con\nla bolsa llena.",
              ["cintas-nido", "plato-ravioles-tuco-2", "noquis-espinaca", "raviolon-masa-verde", "plancha-verde", "plato-ravioles-verdes"]),
}


def foto(n):
    return cargar(f"fotos/redes/{n}.jpg", W, H)


def tenir(im, a=0.32):
    """Sin tinte oscuro: la foto queda limpia, apenas cálida."""
    return Image.blend(im, Image.new("RGB", im.size, (250, 236, 210)), a * 0.25)


def texto(base, t, y, f, color, n=999, sombra=True):
    def dib(d, c):
        yy = y
        for linea in t.split("\n"):
            vis = linea[:max(0, n)]; n_ = len(linea)
            d.text((W // 2 - d.textlength(linea, font=f) / 2, yy), vis, font=f, fill=c)
            yy += int(f.size * 1.08); n_l = n_
        return yy
    if sombra:  # banda verde translúcida detrás del texto (se lee sobre fotos claras)
        dd = ImageDraw.Draw(base); lineas = t.split("\n")
        ancho = max(dd.textlength(l, font=f) for l in lineas); alto = int(f.size * 1.08) * len(lineas)
        capa = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(capa).rounded_rectangle((W // 2 - ancho / 2 - 50, y - 30, W // 2 + ancho / 2 + 50, y + alto + 30), 44,
                                                 fill=CREMA + (232,), outline=MOSTAZA + (255,), width=6)
        base.paste(capa, (0, 0), capa)
    d = ImageDraw.Draw(base)
    restantes = n
    yy = y
    for linea in t.split("\n"):
        vis = linea[:max(0, restantes)]; restantes -= len(linea)
        d.text((W // 2 - d.textlength(linea, font=f) / 2, yy), vis, font=f, fill=color); yy += int(f.size * 1.08)


def cierre():
    L, d = fondo_club()
    logo_club(L, W // 2, 640, 600)
    centrado(d, 1000, "La Presumida", serif(120, 650), TERRA)
    centrado(d, 1150, "Rica, fresca y casera", serif(74, 500, it=True), TX)
    d.rounded_rectangle((250, 1300, W - 250, 1400), 50, fill=MOSTAZA)
    d.text((W // 2, 1350), "Florida · Beccar", font=sans(46, "SemiBold"), fill=TX, anchor="mm")
    return L.convert("RGB")


def cuadros(clave):
    gancho, remate, fotos = SERIE[clave]
    fondo = tenir(foto(fotos[0]), 0.38)
    f1 = serif(104 if max(len(l) for l in gancho.split("\n")) < 22 else 92, 600)
    f2 = serif(140 if max(len(l) for l in remate.split("\n")) < 16 else 112, 650, it=True)
    total_g = len(gancho.replace("\n", "")); t_g = min(2.6, total_g / 18)
    for i in range(int((t_g + 0.9) * FPS)):
        im = fondo.copy(); texto(im, gancho, 760, f1, TERRA, int(total_g * min(1, (i / FPS) / t_g))); yield im
    for k, n in enumerate(fotos[1:]):
        ph = tenir(foto(n), 0.22)
        for i in range(int(0.62 * FPS)):
            z = 1 + 0.06 * i / (0.62 * FPS); ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
            im = ph.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
            texto(im, remate, 1220, f2, TERRA); yield im
    c = cierre()
    for i in range(int(2.6 * FPS)):
        yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


def render(clave):
    salida = os.path.join(B, "videos", f"viral-{clave}.mp4")
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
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
    # portada (para la cuadrícula: todo en el centro)
    p = tenir(foto(SERIE[clave][2][0]), 0.38); texto(p, SERIE[clave][0], 640, serif(96, 600), TERRA)
    texto(p, SERIE[clave][1], 1020, serif(120, 650, it=True), TERRA); p.save(salida.replace(".mp4", "-portada.jpg"), quality=92)
    print("ok", salida, round(total, 1))


if __name__ == "__main__":
    for c in (sys.argv[1:] or SERIE): render(c)
