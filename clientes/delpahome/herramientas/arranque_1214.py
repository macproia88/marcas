"""Primeras 3 piezas de Delpa Home (para aprobar): carrusel checklist, reel '¿flete o mudanza?' e historia de presupuesto.
Solo usa datos que publicó el cliente (servicios, sede en Caseros, CABA y GBA, WhatsApp 11 3156-7291). Sin fotos de stock ni personas.
Uso: python3 clientes/delpahome/herramientas/arranque_1214.py
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.abspath(__file__))
C = os.path.dirname(B)
IMG = os.path.join(C, "img", "1214"); VID = os.path.join(C, "videos")
os.makedirs(IMG, exist_ok=True); os.makedirs(VID, exist_ok=True)

NAR = (255, 106, 19); NEG = (18, 18, 18); BLA = (255, 255, 255); GRI = (170, 170, 170)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
WA = "11 3156-7291"

def f(p, s): return ImageFont.truetype(p, s)

def base(w, h):
    im = Image.new("RGB", (w, h), NEG); d = ImageDraw.Draw(im)
    # diagonales naranjas en la esquina (como las piezas actuales)
    for k in range(3):
        o = k * 46
        d.polygon([(w - 260 + o, 0), (w - 220 + o, 0), (w + o, 220), (w + o, 260)], fill=NAR)
    d.text((70, 64), "MUDANZAS", font=f(INTB, 34), fill=BLA)
    d.text((70 + d.textlength("MUDANZAS ", font=f(INTB, 34)), 64), "DELPA", font=f(INTB, 34), fill=NAR)
    return im, d

def pie(im, d, w, h):
    d.rectangle([0, h - 150, w, h], fill=NAR)
    d.text((70, h - 128), "PEDÍ TU PRESUPUESTO POR WHATSAPP", font=f(INTB, 30), fill=NEG)
    d.text((70, h - 90), WA, font=f(ANTON, 58), fill=NEG)
    t = "Sede en Caseros · CABA y GBA"
    d.text((w - 70 - d.textlength(t, font=f(INTB, 26)), h - 72), t, font=f(INTB, 26), fill=NEG)

def fit(d, txt, fuente, tam, ancho):
    while tam > 20 and d.textlength(txt, font=f(fuente, tam)) > ancho: tam -= 4
    return f(fuente, tam)

def wrap(d, txt, font, ancho):
    out, linea = [], ""
    for p in txt.split():
        prueba = (linea + " " + p).strip()
        if d.textlength(prueba, font=font) <= ancho: linea = prueba
        else: out.append(linea); linea = p
    if linea: out.append(linea)
    return out

def camion(d, x, y, esc=1.0):
    s = esc
    d.rectangle([x, y, x + 300 * s, y + 130 * s], fill=NAR)
    d.polygon([(x + 300 * s, y + 40 * s), (x + 380 * s, y + 40 * s), (x + 420 * s, y + 90 * s), (x + 420 * s, y + 130 * s), (x + 300 * s, y + 130 * s)], fill=BLA)
    d.polygon([(x + 315 * s, y + 52 * s), (x + 372 * s, y + 52 * s), (x + 400 * s, y + 88 * s), (x + 315 * s, y + 88 * s)], fill=NEG)
    for cx in (x + 80 * s, x + 350 * s):
        d.ellipse([cx - 32 * s, y + 105 * s, cx + 32 * s, y + 169 * s], fill=BLA)
        d.ellipse([cx - 14 * s, y + 123 * s, cx + 14 * s, y + 151 * s], fill=NEG)

# ---------- 1) Carrusel checklist (1080x1350) ----------
W, H = 1080, 1350
slides = [
    ("portada", "¿TE MUDÁS?", "Guardá esta checklist y mudate sin estrés →"),
    ("2 SEMANAS ANTES", None, ["Pedí presupuesto con tiempo.", "Definí qué llevás y qué no (vendé, regalá o donás lo que sobra).", "Conseguí cajas, cinta y marcador."]),
    ("1 SEMANA ANTES", None, ["Empacá primero lo que casi no usás.", "Rotulá cada caja con el ambiente: COCINA, DORMITORIO, BAÑO.", "Avisá en el edificio y consultá si hay que reservar el ascensor."]),
    ("EL DÍA ANTES Y EL DÍA", None, ["Vaciá y desconectá la heladera el día anterior.", "Armá un bolso aparte: documentos, llaves, cargadores y remedios.", "Dejá libre el paso a la puerta para cargar más rápido."]),
    ("cierre", "MUDATE TRANQUILO", "Del resto nos encargamos nosotros."),
]
for i, (tit, grande, cuerpo) in enumerate(slides, 1):
    im, d = base(W, H)
    if tit == "portada":
        d.text((70, 300), grande, font=f(ANTON, 190), fill=NAR)
        for j, l in enumerate(wrap(d, cuerpo, f(INTB, 54), W - 140)):
            d.text((70, 560 + j * 70), l, font=f(INTB, 54), fill=BLA)
        camion(d, 70, 860, 1.1)
        d.text((70, H - 110), "CHECKLIST DE MUDANZA · 1/5", font=f(INTB, 30), fill=GRI)
    elif tit == "cierre":
        d.text((70, 260), grande, font=fit(d, grande, ANTON, 150, W - 140), fill=NAR)
        d.text((70, 460), cuerpo, font=f(INTB, 50), fill=BLA)
        items = ["Casas, deptos y oficinas", "Muebles y electrodomésticos", "Cargas sueltas", "Caja mudancera: tus cosas viajan cubiertas"]
        for j, l in enumerate(items):
            d.rectangle([70, 600 + j * 92, 98, 628 + j * 92], fill=NAR)
            d.text((124, 590 + j * 92), l, font=f(INTB, 42), fill=BLA)
        pie(im, d, W, H)
    else:
        d.text((70, 220), f"PASO {i - 1}", font=f(INTB, 36), fill=NAR)
        d.text((70, 270), tit, font=f(ANTON, 110), fill=BLA)
        y = 480
        for l in cuerpo:
            d.rectangle([70, y + 14, 100, y + 44], outline=NAR, width=5)
            d.line([(76, y + 28), (85, y + 38), (98, y + 16)], fill=NAR, width=5)
            for j, ll in enumerate(wrap(d, l, f(INTB, 48), W - 220)):
                d.text((130, y + j * 62), ll, font=f(INTB, 48), fill=BLA)
            y += 62 * len(wrap(d, l, f(INTB, 48), W - 220)) + 60
        d.text((70, H - 110), f"CHECKLIST DE MUDANZA · {i}/5", font=f(INTB, 30), fill=GRI)
    im.save(os.path.join(IMG, f"carrusel-checklist-{i}.jpg"), quality=92)

# ---------- 3) Historia presupuesto (1080x1920) ----------
W2, H2 = 1080, 1920
im, d = base(W2, H2)
d.text((70, 300), "¿TENÉS QUE", font=f(ANTON, 150), fill=BLA)
d.text((70, 480), "MUDARTE?", font=f(ANTON, 190), fill=NAR)
camion(d, 70, 780, 1.4)
for j, l in enumerate(["Mudanzas y fletes", "Casas, deptos y oficinas", "Muebles, electrodomésticos y cargas sueltas", "Todo el AMBA"]):
    d.text((70, 1110 + j * 78), "• " + l, font=fit(d, "• " + l, INTB, 46, W2 - 140), fill=BLA)
d.rectangle([0, H2 - 470, W2, H2 - 250], fill=NAR)
d.text((70, H2 - 450), "ESCRIBINOS Y TE PASAMOS PRESUPUESTO", font=f(INTB, 34), fill=NEG)
d.text((70, H2 - 400), "WA " + WA, font=f(ANTON, 110), fill=NEG)
d.text((70, H2 - 200), "Sede en Caseros · CABA y GBA", font=f(INTB, 36), fill=GRI)
im.save(os.path.join(IMG, "historia-presupuesto.jpg"), quality=92)

# ---------- 2) Reel '¿Flete o mudanza?' (1080x1920, ~12 s) ----------
tramos = [
    ("¿FLETE", "O MUDANZA?", "Te ayudamos a elegir ↓", 2.4),
    ("FLETE", None, "Un mueble, la heladera, el lavarropas o cargas sueltas.", 3.0),
    ("MUDANZA", None, "La casa, el depto o la oficina completa.", 3.0),
    ("SEA CUAL SEA", None, "Pedí tu presupuesto por WhatsApp: " + WA, 3.6),
]
tmp = tempfile.mkdtemp()
lista = []
for k, (a, b2, txt, dur) in enumerate(tramos):
    im, d = base(W2, H2)
    d.text((70, 520), a, font=fit(d, a, ANTON, 200, W2 - 140), fill=NAR if k else BLA)
    if b2: d.text((70, 760), b2, font=f(ANTON, 170), fill=NAR)
    yt = 1000 if b2 else 820
    for j, l in enumerate(wrap(d, txt, f(INTB, 64), W2 - 140)):
        d.text((70, yt + j * 84), l, font=f(INTB, 64), fill=BLA)
    camion(d, 70, 1380, 1.2)
    d.text((70, 1700), "Sede en Caseros · CABA y GBA", font=f(INTB, 38), fill=GRI)
    p = os.path.join(tmp, f"t{k}.png"); im.save(p)
    lista.append((p, dur))
partes = []
for k, (p, dur) in enumerate(lista):
    o = os.path.join(tmp, f"v{k}.mp4")
    fr = int(dur * 30)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", p, "-t", str(dur), "-vf",
                    f"scale=1188:2112,zoompan=z='1+0.0015*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", o], check=True)
    partes.append(o)
dur = sum(x[1] for x in lista)
with open(os.path.join(tmp, "l.txt"), "w") as fh:
    fh.writelines(f"file '{x}'\n" for x in partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
musica = os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py")
subprocess.run([sys.executable, musica, os.path.join(tmp, "m.wav"), str(dur), "energico"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, "1214-reel-flete-o-mudanza.mp4")], check=True)
print("listo")
