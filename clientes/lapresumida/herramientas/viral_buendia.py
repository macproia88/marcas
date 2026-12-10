"""Reel formato viral "¿Buen día? pasta / ¿Mal día? pasta..." (visto en IG, dic 2026) con fotos de La Presumida.
Cada línea cae con un corte de foto; cierra con el pedido de compartir ("mandáselo a..."), que es lo que más suma alcance.
Estética del club. Uso: python3 viral_buendia.py -> videos/viral-buendia.mp4 (+ -mudo, -portada)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, W, H, FPS, BORDO as TERRA
from semana import B, serif
from viral_serie import texto, tenir, cierre, CREMA

LINEAS = [("¿Buen día?", "plato-noquis-tuco"), ("¿Mal día?", "plato-ravioles-verdes"), ("¿Llueve?", "raviolon-verdura"),
          ("¿Hace calor?", "plancha-verde"), ("¿Visitas?", "plato-ravioles-tuco"), ("¿Domingo?", "ravioles-huevo"),
          ("¿Pasta?", "cintas-nido")]
SALIDA = os.path.join(B, "videos", "viral-buendia.mp4")


def cuadros():
    for k, (preg, foto) in enumerate(LINEAS):
        ph = tenir(cargar(f"fotos/redes/{foto}.jpg", W, H, 0.5, 0.5), 0.3)
        dur = 1.05 if k < len(LINEAS) - 1 else 1.6
        for i in range(int(dur * FPS)):
            z = 1 + 0.07 * i / (dur * FPS); ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
            im = ph.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
            texto(im, preg, 760, serif(120, 650), TERRA)
            if i > 0.4 * FPS: texto(im, "Pasta.", 1040, serif(150, 700, it=True), TERRA)
            yield im
    fin = tenir(cargar("fotos/full/DdwM3KKjLVI.jpg", W, H), 0.3)
    for i in range(int(2.2 * FPS)):
        im = fin.copy(); texto(im, "Mandáselo a tu\ncompañera de pasta", 820, serif(104, 650, it=True), TERRA); yield im
    c = cierre()
    for i in range(int(2.4 * FPS)): yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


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
p = tenir(cargar("fotos/redes/cintas-medianas.jpg", W, H), 0.3); texto(p, "¿Buen día? ¿Mal día?", 760, serif(100, 650), TERRA)
texto(p, "Pasta.", 1000, serif(150, 700, it=True), TERRA); p.save(SALIDA.replace(".mp4", "-portada.jpg"), quality=92)
print("ok", SALIDA, round(total, 1))
