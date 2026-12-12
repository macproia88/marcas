"""Reel institucional de Delpa (~20 s) con fotos reales, para sumarle voz en off con voz-en-off.yml.
Uso: python3 clientes/delpahome/herramientas/reel_servicio.py
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
# reusa solo las funciones de estilo de semana_1214.py (sin correr sus piezas)
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "semana_1214.py"), encoding="utf-8").read()
exec(_src[:_src.index("# ---------- Carrusel")].replace("__file__", repr(os.path.join(os.path.dirname(os.path.abspath(__file__)), "semana_1214.py"))))

C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VID = os.path.join(C, "videos")
tmp = tempfile.mkdtemp(); partes = []
def clip(png, dur, k, zoom=True):
    o = os.path.join(tmp, f"c{k:02d}.mp4"); fr = int(dur * 30); z = "1+0.001*on" if zoom else "1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(dur), "-vf",
                    f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", o], check=True); partes.append(o)
tomas = [("camion-07.jpg", "MUDANZAS DELPA", 2.6), ("cargas-15.jpg", "CASAS Y DEPTOS", 2.4), ("cargas-24.jpg", "OFICINAS", 2.2),
         ("cargas-02.jpg", "ELECTRODOMÉSTICOS", 2.4), ("cargas-25.jpg", "MUEBLES", 2.2), ("cargas-09.jpg", "CARGAS SUELTAS", 2.2),
         ("cargas-27.jpg", "CAJA CUBIERTA", 2.4)]
for k, (fn, t, d_) in enumerate(tomas):
    im = foto(fn, 1080, 1920); degrade(im, 520); degrade(im, 260, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etiqueta(d, t, 78, 1640, 80); p = os.path.join(tmp, f"p{k}.png"); im.save(p); clip(p, d_, k)
im, d = fondo(1080, 1920)
d.text((60, 520), "CABA Y GBA", font=f(ANTON, 190), fill=BLA); d.text((60, 760), "Sede en Caseros", font=f(INTB, 64), fill=NAR)
d.text((60, 960), "Pedí tu presupuesto por WhatsApp", font=f(INTB, 52), fill=BLA)
d.rectangle([0, 1100, 1080, 1340], fill=NAR); d.text((60, 1130), WA, font=f(ANTON, 160), fill=NEG)
p = os.path.join(tmp, "pz.png"); im.save(p); clip(p, 3.6, 99, zoom=False)
dur = sum(x[2] for x in tomas) + 3.6
with open(os.path.join(tmp, "l.txt"), "w") as fh: fh.writelines(f"file '{x}'\n" for x in partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
subprocess.run([sys.executable, os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py"), os.path.join(tmp, "m.wav"), str(dur), "tranquilo"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, "1221-reel-servicio.mp4")], check=True)
print("listo", round(dur, 1))
