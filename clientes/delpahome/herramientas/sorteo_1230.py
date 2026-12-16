"""Reel + historias del SORTEO de Delpa (flete solo camioneta 3 h, sorteo 30/12). Para aprobar.
Uso: python3 clientes/delpahome/herramientas/sorteo_1230.py
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
_aqui = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_aqui, "semana_1214.py"), encoding="utf-8").read()
exec(_src[:_src.index("# ---------- Carrusel")].replace("__file__", repr(os.path.join(_aqui, "semana_1214.py"))))
IMG = os.path.join(C, "img", "sorteo"); os.makedirs(IMG, exist_ok=True)
ZONAS = ["CABA", "Tres de Febrero", "San Martín", "Vicente López y alrededores", "Ramos Mejía", "San Justo", "Morón", "Hurlingham"]

def etq(d, txt, y, t=72):
    fo = fit(d, txt, ANTON, t, 940); w = d.textlength(txt, font=fo); s = fo.size
    d.rectangle([60, y - 8, 78 + w + 18, y + s + 14], fill=NAR); d.text((78, y), txt, font=fo, fill=NEG)

def cuadro(fn, arriba, grande, abajo=None):
    im = foto(fn, 1080, 1920); degrade(im, 1000); degrade(im, 300, arriba=True); d = ImageDraw.Draw(im); marca(d)
    if arriba: etq(d, arriba, 1080, 64)
    yy = 1200
    for l in grande:
        fo = fit(d, l, ANTON, 170, 960); d.text((60, yy), l, font=fo, fill=BLA); yy += fo.size + 20
    if abajo: d.text((60, yy + 20), abajo, font=fit(d, abajo, INTB, 54, 960), fill=BLA)
    return im

tmp = tempfile.mkdtemp(); partes = []
def clip(im, dur, k, zoom=True):
    p = os.path.join(tmp, f"p{k:02d}.png"); im.save(p); o = os.path.join(tmp, f"c{k:02d}.mp4"); fr = int(dur * 30)
    z = "1+0.0012*on" if zoom else "1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", p, "-t", str(dur), "-vf",
                    f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", o], check=True); partes.append(o)

# 0 gancho
im, d = fondo(1080, 1920)
d.text((60, 480), "🚨".replace("🚨", "¡SORTEO!"), font=f(ANTON, 150), fill=NAR)
d.text((60, 680), "GANATE UN", font=f(ANTON, 190), fill=BLA)
d.text((60, 900), "FLETE GRATIS", font=fit(d, "FLETE GRATIS", ANTON, 200, 960), fill=NAR)
d.text((60, 1180), "Mirá cómo participar ↓", font=f(INTB, 60), fill=BLA)
clip(im, 2.4, 0, zoom=False)
clip(cuadro("camion-07.jpg", "EL PREMIO", ["3 HORAS DE", "CAMIONETA"], "Solo camioneta, sin peones"), 2.6, 1)
im, d = fondo(1080, 1920)
d.text((60, 300), "VÁLIDO EN", font=f(ANTON, 150), fill=NAR)
for j, z in enumerate(ZONAS):
    d.rectangle([60, 560 + j * 112, 92, 592 + j * 112], fill=NAR); d.text((120, 538 + j * 112), z, font=fit(d, z, INTB, 64, 900), fill=BLA)
clip(im, 3.0, 50, zoom=False)
pasos = [("cargas-15.jpg", "PASO 1", ["SEGUÍ A", "@DELPAHOME_"]),
         ("cargas-02.jpg", "PASO 2", ["DALE", "ME GUSTA"]),
         ("cargas-14.jpg", "PASO 3", ["ETIQUETÁ A 2", "AMIGOS"], "que se muden pronto"),
         ("cargas-24.jpg", "CHANCE EXTRA", ["COMPARTILO", "EN HISTORIAS"])]
for k, p in enumerate(pasos, 2):
    clip(cuadro(p[1 - 1] if False else p[0], p[1], p[2], p[3] if len(p) > 3 else None), 2.1, k)
im, d = fondo(1080, 1920)
d.text((60, 520), "SORTEAMOS EL", font=f(ANTON, 150), fill=BLA)
d.text((60, 710), "MARTES 30/12", font=fit(d, "MARTES 30/12", ANTON, 200, 960), fill=NAR)
d.text((60, 980), "Lo anunciamos en historias", font=f(INTB, 58), fill=BLA)
d.text((60, 1200), "MUDATE TRANQUILO", font=f(ANTON, 110), fill=NAR)
d.text((60, 1350), "Fletes y mudanzas · CABA y GBA", font=f(INTB, 46), fill=GRI)
clip(im, 3.2, 99, zoom=False)
dur = 2.4 + 2.6 + 3.0 + 2.1 * len(pasos) + 3.2
with open(os.path.join(tmp, "l.txt"), "w") as fh: fh.writelines(f"file '{x}'\n" for x in partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
subprocess.run([sys.executable, os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py"), os.path.join(tmp, "m.wav"), str(dur), "energico"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, "sorteo-reel.mp4")], check=True)

# Historias: anuncio y cuenta regresiva
def hist(t1, t2, t3, nombre, fn=None):
    if fn:
        im = foto(fn, 1080, 1920); degrade(im, 1400); degrade(im, 1400); degrade(im, 280, arriba=True); d = ImageDraw.Draw(im); marca(d); y0 = 900
    else:
        im, d = fondo(1080, 1920); y0 = 520
    d.text((60, y0), t1, font=fit(d, t1, ANTON, 150, 960), fill=BLA)
    d.text((60, y0 + 200), t2, font=fit(d, t2, ANTON, 190, 960), fill=NAR)
    for j, l in enumerate(wrap(d, t3, f(INTB, 54), 960)): d.text((60, y0 + 460 + j * 72), l, font=f(INTB, 54), fill=BLA)
    im.save(os.path.join(IMG, nombre), quality=90)
hist("¡SORTEO!", "FLETE GRATIS", "3 horas de camioneta, sin peones. Entrá al reel y participá.", "h-sorteo-anuncio.jpg", "camion-07.jpg")
hist("¿YA ESTÁS", "PARTICIPANDO?", "Seguinos, like y etiquetá a 2 amigos en el reel del sorteo.", "h-sorteo-recordatorio.jpg")
hist("ÚLTIMOS DÍAS", "PARA PARTICIPAR", "El martes 30/12 sorteamos un flete gratis.", "h-sorteo-ultimos.jpg", "cargas-15.jpg")
hist("HOY", "SORTEAMOS", "Esta noche anunciamos al ganador en historias.", "h-sorteo-hoy.jpg")
print("listo", round(dur, 1))
