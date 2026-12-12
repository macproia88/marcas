"""Piezas con fotos reales de Delpa (para aprobar): reel 'Así cargamos', carrusel 'Lo que llevamos' y 3 historias.
Solo se describe lo que se ve en cada foto. Se usan fotos sin patente a la vista.
Uso: python3 clientes/delpahome/herramientas/fotos_1218.py
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

B = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(B)
F = os.path.join(C, "fotos"); IMG = os.path.join(C, "img", "1218"); VID = os.path.join(C, "videos")
os.makedirs(IMG, exist_ok=True)
NAR = (255, 106, 19); NEG = (18, 18, 18); BLA = (255, 255, 255)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
WA = "11 3156-7291"
f = lambda p, s: ImageFont.truetype(p, s)

def foto(nombre, w, h):
    im = ImageOps.exif_transpose(Image.open(os.path.join(F, nombre.split("-")[0], nombre))).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.45))

def degrade(im, alto, arriba=False):
    w, h = im.size
    g = Image.new("L", (1, alto))
    for y in range(alto):
        g.putpixel((0, y), int(230 * ((alto - y) / alto if arriba else y / alto) ** 1.4))
    g = g.resize((w, alto))
    capa = Image.new("RGB", (w, alto), NEG)
    im.paste(capa, (0, 0 if arriba else h - alto), g)

def marca(d, x=60, y=56, t=34):
    d.text((x, y), "MUDANZAS", font=f(INTB, t), fill=BLA)
    d.text((x + d.textlength("MUDANZAS ", font=f(INTB, t)), y), "DELPA", font=f(INTB, t), fill=NAR)

def etiqueta(d, txt, x, y, t=54):
    fo = f(ANTON, t); w = d.textlength(txt, font=fo)
    d.rectangle([x - 18, y - 8, x + w + 18, y + t + 14], fill=NAR)
    d.text((x, y), txt, font=fo, fill=NEG)

def fit(d, txt, fuente, tam, ancho):
    while tam > 20 and d.textlength(txt, font=f(fuente, tam)) > ancho: tam -= 4
    return f(fuente, tam)

# ---------- Reel "Así cargamos" (1080x1920) ----------
tomas = [("cargas-02.jpg", "HELADERA Y LAVARROPAS"), ("cargas-01.jpg", "SILLAS Y ELECTRO"), ("cargas-15.jpg", "MUDANZA COMPLETA"),
         ("cargas-13.jpg", "BICIS"), ("cargas-20.jpg", "FREEZERS"), ("cargas-25.jpg", "MUEBLES"), ("cargas-23.jpg", "TODO EMBALADO")]
tmp = tempfile.mkdtemp(); partes = []
def clip(png, dur, k, zoom=True):
    o = os.path.join(tmp, f"c{k}.mp4"); fr = int(dur * 30)
    z = "1+0.0012*on" if zoom else "1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(dur), "-vf",
                    f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", o], check=True)
    partes.append(o)
# portada
im = foto("camion-07.jpg", 1080, 1920); degrade(im, 1100); d = ImageDraw.Draw(im); marca(d)
d.text((60, 1080), "ASÍ", font=f(ANTON, 230), fill=BLA); d.text((60, 1330), "CARGAMOS", font=f(ANTON, 200), fill=NAR)
d.text((60, 1600), "Trabajos reales · CABA y GBA", font=f(INTB, 48), fill=BLA)
p = os.path.join(tmp, "p0.png"); im.save(p); clip(p, 2.2, 0)
for k, (fn, txt) in enumerate(tomas, 1):
    im = foto(fn, 1080, 1920); degrade(im, 520); degrade(im, 260, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etiqueta(d, txt, 78, 1640, 76)
    p = os.path.join(tmp, f"p{k}.png"); im.save(p); clip(p, 1.6, k)
# cierre
im = Image.new("RGB", (1080, 1920), NEG); d = ImageDraw.Draw(im); marca(d)
d.text((60, 560), "¿QUÉ HAY QUE", font=f(ANTON, 150), fill=BLA); d.text((60, 740), "LLEVAR?", font=f(ANTON, 210), fill=NAR)
d.text((60, 1020), "Pedí tu presupuesto por WhatsApp", font=f(INTB, 54), fill=BLA)
d.rectangle([0, 1160, 1080, 1400], fill=NAR); d.text((60, 1190), WA, font=f(ANTON, 160), fill=NEG)
d.text((60, 1480), "Sede en Caseros · CABA y GBA", font=f(INTB, 44), fill=(170, 170, 170))
p = os.path.join(tmp, "pz.png"); im.save(p); clip(p, 3.0, 99, zoom=False)
dur = 2.2 + 1.6 * len(tomas) + 3.0
with open(os.path.join(tmp, "l.txt"), "w") as fh: fh.writelines(f"file '{x}'\n" for x in partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
subprocess.run([sys.executable, os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py"), os.path.join(tmp, "m.wav"), str(dur), "urbano"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, "1218-reel-asi-cargamos.mp4")], check=True)

# ---------- Carrusel "Lo que llevamos" (1080x1350) ----------
W, H = 1080, 1350
im = foto("cargas-14.jpg", W, H); degrade(im, 760); d = ImageDraw.Draw(im); marca(d)
d.text((60, 760), "LO QUE", font=f(ANTON, 150), fill=BLA); d.text((60, 930), "LLEVAMOS", font=f(ANTON, 170), fill=NAR)
d.text((60, 1150), "Fotos reales de nuestros fletes →", font=f(INTB, 44), fill=BLA)
im.save(os.path.join(IMG, "carrusel-llevamos-1.jpg"), quality=90)
sl = [("cargas-02.jpg", "Heladeras y lavarropas"), ("cargas-20.jpg", "Freezers"), ("cargas-18.jpg", "Bidones de agua"),
      ("cargas-13.jpg", "Bicis y electro"), ("cargas-25.jpg", "Muebles y mesas"), ("cargas-15.jpg", "Mudanzas completas")]
for k, (fn, txt) in enumerate(sl, 2):
    im = foto(fn, W, H); degrade(im, 380); degrade(im, 200, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etiqueta(d, txt.upper(), 78, 1180, 62)
    im.save(os.path.join(IMG, f"carrusel-llevamos-{k}.jpg"), quality=90)
im = Image.new("RGB", (W, H), NEG); d = ImageDraw.Draw(im); marca(d)
d.text((60, 300), "¿Y LO TUYO?", font=f(ANTON, 170), fill=NAR)
for j, l in enumerate(["Mudanzas: casas, deptos y oficinas", "Fletes: muebles, electro y cargas sueltas", "Caja cubierta: todo viaja protegido"]):
    d.rectangle([60, 560 + j * 90, 88, 588 + j * 90], fill=NAR); d.text((114, 550 + j * 90), l, font=f(INTB, 42), fill=BLA)
d.rectangle([0, H - 300, W, H], fill=NAR)
d.text((60, H - 270), "PEDÍ TU PRESUPUESTO POR WHATSAPP", font=f(INTB, 36), fill=NEG)
d.text((60, H - 220), WA, font=f(ANTON, 130), fill=NEG)
im.save(os.path.join(IMG, f"carrusel-llevamos-{len(sl) + 2}.jpg"), quality=90)

# ---------- 3 historias con fotos (1080x1920) ----------
hs = [("camion-07.jpg", "CAJA CUBIERTA", "Tus cosas viajan tapadas y protegidas"),
      ("cargas-07.jpg", "HOY LLEVAMOS", "Muebles, parlante y electrodomésticos"),
      ("cargas-24.jpg", "TODO BIEN ATADO", "Cada carga viaja firme y embalada")]
for k, (fn, t1, t2) in enumerate(hs, 1):
    im = foto(fn, 1080, 1920); degrade(im, 820); degrade(im, 280, arriba=True); d = ImageDraw.Draw(im); marca(d)
    d.text((60, 1240), t1, font=fit(d, t1, ANTON, 150, 960), fill=NAR)
    d.text((60, 1430), t2, font=fit(d, t2, INTB, 50, 960), fill=BLA)
    d.rectangle([0, 1600, 1080, 1780], fill=NAR); d.text((60, 1615), "WA " + WA, font=f(ANTON, 120), fill=NEG)
    im.save(os.path.join(IMG, f"historia-foto-{k}.jpg"), quality=90)
print("listo", round(dur, 1))
