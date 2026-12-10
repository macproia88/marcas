"""Reel de interacción "Elegí uno" (formato esto-o-esto): dos productos en pantalla partida, el que mira elige y comenta.
Busca comentarios (el algoritmo de IG premia los comentarios). Estética del club.
Uso: python3 viral_elegi.py -> videos/viral-elegi.mp4 (+ -mudo, -portada)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, W, H, FPS, BORDO as TERRA, MOSTAZA, CREMA, TX
from semana import B, serif
from viral_serie import texto, tenir, cierre

RONDAS = [("Ravioles", "plancha-blanca", "Ñoquis", "plato-noquis-tuco"),
          ("Masa verde", "plancha-verde", "Masa clásica", "ravioles-huevo"),
          ("Jamón y ricota", "raviolon-jamon-ricota", "Verdura", "raviolon-verdura"),
          ("Con tuco", "plato-ravioles-tuco", "Manteca y queso", "plato-ravioles-verdes"),
          ("Cintas", "cintas-nido", "Raviolón de salmón", "salmon-entero")]
SALIDA = os.path.join(B, "videos", "viral-elegi.mp4")
MED = H // 2


def pildora(im, txt, cx, cy, f, fondo=CREMA, color=TERRA):
    d = ImageDraw.Draw(im); w = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - w / 2 - 40, cy - f.size * 0.75, cx + w / 2 + 40, cy + f.size * 0.75), 60, fill=fondo, outline=MOSTAZA, width=6)
    d.text((cx - w / 2, cy - f.size * 0.62), txt, font=f, fill=color)


def pantalla(a, fa, b, fb, k, prog):
    im = Image.new("RGB", (W, H), CREMA)
    im.paste(tenir(cargar(f"fotos/redes/{fa}.jpg", W, MED - 6), 0.15), (0, 0))
    im.paste(tenir(cargar(f"fotos/redes/{fb}.jpg", W, MED - 6), 0.15), (0, MED + 6))
    d = ImageDraw.Draw(im); d.rectangle((0, MED - 6, W, MED + 6), fill=MOSTAZA)
    pildora(im, a, W // 2, MED - 150, serif(78, 650)); pildora(im, b, W // 2, MED + 150, serif(78, 650))
    d.ellipse((W // 2 - 80, MED - 80, W // 2 + 80, MED + 80), fill=TERRA, outline=MOSTAZA, width=8)
    f = serif(84, 700, it=True); d.text((W // 2 - d.textlength("o", font=f) / 2, MED - 62), "o", font=f, fill=CREMA)
    pildora(im, f"Ronda {k}/{len(RONDAS)}", W // 2, 170, serif(54, 600))
    d.rounded_rectangle((90, H - 130, W - 90, H - 104), 13, fill=CREMA)  # barrita de tiempo
    d.rounded_rectangle((90, H - 130, 90 + max(26, int((W - 180) * (1 - prog))), H - 104), 13, fill=TERRA)
    return im


def cuadros():
    g = tenir(cargar("fotos/redes/plato-ravioles-tuco-2.jpg", W, H), 0.35)
    for i in range(int(2.0 * FPS)):
        im = g.copy(); texto(im, "Solo podés\nelegir UNO", 700, serif(130, 700), TERRA)
        if i > 0.6 * FPS: texto(im, "Anotá tus respuestas", 1080, serif(70, 600, it=True), TX)
        yield im
    for k, (a, fa, b, fb) in enumerate(RONDAS, 1):
        n = int(2.3 * FPS)
        for i in range(n): yield pantalla(a, fa, b, fb, k, i / n)
    fin = tenir(cargar("fotos/redes/plato-noquis-tuco.jpg", W, H), 0.4)
    for i in range(int(2.8 * FPS)):
        im = fin.copy(); texto(im, "¿Qué combinación\narmaste?", 640, serif(110, 700), TERRA)
        texto(im, "Contanos en comentarios", 1020, serif(76, 600, it=True), TX); yield im
    c = cierre()
    for i in range(int(2.2 * FPS)): yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait(); total = n / FPS
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", f"{total:.2f}"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-af", f"afade=t=out:st={total-1.2:.2f}:d=1.2", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SALIDA, "-map", "0:v", "-c:v", "copy", "-an", SALIDA.replace(".mp4", "-mudo.mp4")], check=True)
    p = pantalla(*RONDAS[0], 1, 0.0); texto(p, "Elegí uno", 760, serif(120, 700), TERRA); p.save(SALIDA.replace(".mp4", "-portada.jpg"), quality=92)
    print("ok", SALIDA, round(total, 1))
