"""Semana activa 14-20/12 de Delpa: piezas extra (para aprobar).
Feed: carrusel embalaje (15), reel 'Fletes para lo que compraste' (17), carrusel preguntas frecuentes (19), post 'Te mudás en enero' (20).
Historias: 2 por día (13:00 y 20:45). Solo datos del cliente; fotos reales sin patente.
Uso: python3 clientes/delpahome/herramientas/semana_1214.py
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageOps

B = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(B)
F = os.path.join(C, "fotos"); IMG = os.path.join(C, "img", "1214s"); VID = os.path.join(C, "videos")
os.makedirs(IMG, exist_ok=True)
NAR = (255, 106, 19); NEG = (18, 18, 18); BLA = (255, 255, 255); GRI = (170, 170, 170)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
WA = "11 3156-7291"
f = lambda p, s: ImageFont.truetype(p, s)

def foto(nombre, w, h):
    im = ImageOps.exif_transpose(Image.open(os.path.join(F, nombre.split("-")[0], nombre))).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.45))

def degrade(im, alto, arriba=False):
    w, h = im.size; g = Image.new("L", (1, alto))
    for y in range(alto): g.putpixel((0, y), int(230 * ((alto - y) / alto if arriba else y / alto) ** 1.4))
    im.paste(Image.new("RGB", (w, alto), NEG), (0, 0 if arriba else h - alto), g.resize((w, alto)))

def marca(d, x=60, y=56, t=34):
    d.text((x, y), "MUDANZAS", font=f(INTB, t), fill=BLA)
    d.text((x + d.textlength("MUDANZAS ", font=f(INTB, t)), y), "DELPA", font=f(INTB, t), fill=NAR)

def fit(d, txt, fuente, tam, ancho):
    while tam > 20 and d.textlength(txt, font=f(fuente, tam)) > ancho: tam -= 4
    return f(fuente, tam)

def wrap(d, txt, font, ancho):
    out, l = [], ""
    for p in txt.split():
        if d.textlength((l + " " + p).strip(), font=font) <= ancho: l = (l + " " + p).strip()
        else: out.append(l); l = p
    return out + ([l] if l else [])

def etiqueta(d, txt, x, y, t=54):
    fo = f(ANTON, t); w = d.textlength(txt, font=fo)
    d.rectangle([x - 18, y - 8, x + w + 18, y + t + 14], fill=NAR); d.text((x, y), txt, font=fo, fill=NEG)

def fondo(w, h):
    im = Image.new("RGB", (w, h), NEG); d = ImageDraw.Draw(im)
    for k in range(3):
        o = k * 46; d.polygon([(w - 260 + o, 0), (w - 220 + o, 0), (w + o, 220), (w + o, 260)], fill=NAR)
    marca(d); return im, d

def pie(d, w, h):
    d.rectangle([0, h - 150, w, h], fill=NAR)
    d.text((60, h - 128), "PEDÍ TU PRESUPUESTO POR WHATSAPP", font=f(INTB, 30), fill=NEG)
    d.text((60, h - 90), WA, font=f(ANTON, 58), fill=NEG)
    t = "Sede en Caseros · CABA y GBA"; d.text((w - 60 - d.textlength(t, font=f(INTB, 26)), h - 72), t, font=f(INTB, 26), fill=NEG)

def lista_slide(nombre, paso, titulo, items, n, tot, W=1080, H=1350):
    im, d = fondo(W, H)
    d.text((60, 200), paso, font=f(INTB, 36), fill=NAR)
    d.text((60, 250), titulo, font=fit(d, titulo, ANTON, 110, W - 120), fill=BLA)
    y = 450
    for l in items:
        d.rectangle([60, y + 16, 88, y + 44], fill=NAR)
        ls = wrap(d, l, f(INTB, 46), W - 200)
        for j, ll in enumerate(ls): d.text((114, y + j * 60), ll, font=f(INTB, 46), fill=BLA)
        y += 60 * len(ls) + 50
    d.text((60, H - 100), f"{nombre} · {n}/{tot}", font=f(INTB, 28), fill=GRI)
    return im

# ---------- Carrusel "Cómo embalar sin romper nada" (15/12) ----------
W, H = 1080, 1350
im = foto("cargas-23.jpg", W, H); degrade(im, 760); d = ImageDraw.Draw(im); marca(d)
d.text((60, 740), "CÓMO EMBALAR", font=f(ANTON, 130), fill=BLA); d.text((60, 900), "SIN ROMPER NADA", font=f(ANTON, 120), fill=NAR)
d.text((60, 1100), "5 tips para tu mudanza →", font=f(INTB, 46), fill=BLA)
im.save(os.path.join(IMG, "carrusel-embalar-1.jpg"), quality=90)
tips = [("TIP 1", "VAJILLA", ["Envolvé plato por plato en papel.", "Guardalos parados, como discos, no apilados.", "Rellená los huecos para que no se muevan."]),
        ("TIP 2", "CUADROS Y ESPEJOS", ["Cinta en cruz sobre el vidrio.", "Cartón en las esquinas.", "Siempre parados, nunca acostados."]),
        ("TIP 3", "TELE", ["Si tenés la caja original, usala.", "Si no, frazada o cartón de los dos lados.", "Viaja parada."]),
        ("TIP 4", "CAJAS", ["Lo pesado en cajas chicas, lo liviano en grandes.", "Rotulá cada caja con el ambiente.", "Cerrá con cinta arriba y abajo."])]
for k, (p, t, it) in enumerate(tips, 2):
    lista_slide("CÓMO EMBALAR", p, t, it, k, 6).save(os.path.join(IMG, f"carrusel-embalar-{k}.jpg"), quality=90)
im, d = fondo(W, H)
d.text((60, 260), "¿NO TENÉS TIEMPO?", font=fit(d, "¿NO TENÉS TIEMPO?", ANTON, 130, W - 120), fill=NAR)
d.text((60, 440), "Escribinos y lo charlamos.", font=f(INTB, 50), fill=BLA)
d.text((60, 520), "Mudanzas y fletes en CABA y GBA.", font=f(INTB, 50), fill=BLA)
pie(d, W, H); im.save(os.path.join(IMG, "carrusel-embalar-6.jpg"), quality=90)

# ---------- Carrusel "Preguntas frecuentes" (19/12) ----------
im, d = fondo(W, H)
d.text((60, 300), "PREGUNTAS", font=f(ANTON, 170), fill=BLA); d.text((60, 500), "FRECUENTES", font=f(ANTON, 170), fill=NAR)
d.text((60, 760), "Lo que más nos consultan →", font=f(INTB, 50), fill=BLA)
im.save(os.path.join(IMG, "carrusel-faq-1.jpg"), quality=90)
faq = [("¿A DÓNDE VAN?", "Capital Federal y Gran Buenos Aires: todo el AMBA. Tenemos sede en Caseros."),
       ("¿QUÉ LLEVAN?", "Mudanzas de casas, departamentos y oficinas. Fletes de muebles, electrodomésticos y cargas sueltas."),
       ("¿PUEDO CONTRATAR SOLO LA CAMIONETA?", "Sí. Podés pedir solo la camioneta y cargar ustedes, o sumar 1 o 2 peones."),
       ("¿ESTÁ INCLUIDO EL ASCENSOR?", "Sí: planta baja y ascensor están incluidos. Si hay que subir por escalera, se cotiza aparte."),
       ("¿CÓMO VIAJAN MIS COSAS?", "En caja cubierta, tapadas y protegidas.")]
for k, (q, a) in enumerate(faq, 2):
    im, d = fondo(W, H)
    ql = wrap(d, q, f(ANTON, 100), W - 120)
    for j, l in enumerate(ql): d.text((60, 220 + j * 120), l, font=f(ANTON, 100), fill=NAR)
    y = 260 + len(ql) * 120
    for j, l in enumerate(wrap(d, a, f(INTB, 52), W - 120)): d.text((60, y + j * 70), l, font=f(INTB, 52), fill=BLA)
    d.text((60, H - 100), f"PREGUNTAS FRECUENTES · {k}/7", font=f(INTB, 28), fill=GRI)
    im.save(os.path.join(IMG, f"carrusel-faq-{k}.jpg"), quality=90)
im, d = fondo(W, H)
d.text((60, 260), "¿OTRA DUDA?", font=f(ANTON, 160), fill=NAR)
d.text((60, 470), "Escribinos por WhatsApp", font=f(INTB, 52), fill=BLA); d.text((60, 545), "y te pasamos presupuesto.", font=f(INTB, 52), fill=BLA)
pie(d, W, H); im.save(os.path.join(IMG, "carrusel-faq-7.jpg"), quality=90)

# ---------- Post "¿Te mudás en enero?" (20/12) ----------
im = foto("cargas-26.jpg", W, H); degrade(im, 820); d = ImageDraw.Draw(im); marca(d)
d.text((60, 620), "¿TE MUDÁS", font=f(ANTON, 160), fill=BLA); d.text((60, 800), "EN ENERO?", font=f(ANTON, 160), fill=NAR)
d.text((60, 1010), "Reservá tu fecha con tiempo.", font=f(INTB, 50), fill=BLA)
d.rectangle([0, H - 150, W, H], fill=NAR); d.text((60, H - 128), "WHATSAPP", font=f(INTB, 30), fill=NEG)
d.text((60, H - 90), WA, font=f(ANTON, 58), fill=NEG)
im.save(os.path.join(IMG, "post-enero.jpg"), quality=90)

# ---------- Reel "Fletes para lo que compraste" (17/12) ----------
tmp = tempfile.mkdtemp(); partes = []
def clip(png, dur, k, zoom=True):
    o = os.path.join(tmp, f"c{k}.mp4"); fr = int(dur * 30); z = "1+0.0012*on" if zoom else "1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(dur), "-vf",
                    f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", o], check=True); partes.append(o)
im, d = fondo(1080, 1920)
d.text((60, 560), "¿COMPRASTE", font=f(ANTON, 170), fill=BLA); d.text((60, 770), "ALGO GRANDE?", font=f(ANTON, 160), fill=NAR)
d.text((60, 1020), "Te lo llevamos 👇".replace("👇", "↓"), font=f(INTB, 64), fill=BLA)
p = os.path.join(tmp, "p0.png"); im.save(p); clip(p, 2.2, 0, zoom=False)
for k, (fn, t) in enumerate([("cargas-02.jpg", "LA HELADERA"), ("cargas-04.jpg", "EL LAVARROPAS"), ("cargas-13.jpg", "LA BICI"),
                             ("cargas-25.jpg", "LA MESA Y LAS SILLAS"), ("cargas-22.jpg", "LO QUE SEA")], 1):
    im = foto(fn, 1080, 1920); degrade(im, 520); degrade(im, 260, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etiqueta(d, t, 78, 1640, 76); p = os.path.join(tmp, f"p{k}.png"); im.save(p); clip(p, 1.7, k)
im, d = fondo(1080, 1920)
d.text((60, 600), "FLETES", font=f(ANTON, 220), fill=NAR); d.text((60, 860), "CABA Y GBA", font=f(ANTON, 150), fill=BLA)
d.rectangle([0, 1160, 1080, 1400], fill=NAR); d.text((60, 1190), WA, font=f(ANTON, 160), fill=NEG)
d.text((60, 1480), "Sede en Caseros", font=f(INTB, 44), fill=GRI)
p = os.path.join(tmp, "pz.png"); im.save(p); clip(p, 3.0, 99, zoom=False)
dur = 2.2 + 1.7 * 5 + 3.0
with open(os.path.join(tmp, "l.txt"), "w") as fh: fh.writelines(f"file '{x}'\n" for x in partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
subprocess.run([sys.executable, os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py"), os.path.join(tmp, "m.wav"), str(dur), "pop"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, "1217-reel-lo-que-compraste.mp4")], check=True)

# ---------- Historias (1080x1920) ----------
def hist_foto(fn, t1, t2, nombre):
    im = foto(fn, 1080, 1920); degrade(im, 820); degrade(im, 280, arriba=True); d = ImageDraw.Draw(im); marca(d)
    d.text((60, 1240), t1, font=fit(d, t1, ANTON, 150, 960), fill=NAR)
    d.text((60, 1430), t2, font=fit(d, t2, INTB, 50, 960), fill=BLA)
    d.rectangle([0, 1600, 1080, 1780], fill=NAR); d.text((60, 1615), "WA " + WA, font=f(ANTON, 120), fill=NEG)
    im.save(os.path.join(IMG, nombre), quality=90)
def hist_texto(t1, t2, t3, nombre):
    im, d = fondo(1080, 1920)
    d.text((60, 520), t1, font=fit(d, t1, ANTON, 170, 960), fill=BLA)
    d.text((60, 730), t2, font=fit(d, t2, ANTON, 190, 960), fill=NAR)
    for j, l in enumerate(wrap(d, t3, f(INTB, 54), 960)): d.text((60, 1010 + j * 72), l, font=f(INTB, 54), fill=BLA)
    d.rectangle([0, 1450, 1080, 1630], fill=NAR); d.text((60, 1465), "WA " + WA, font=f(ANTON, 120), fill=NEG)
    im.save(os.path.join(IMG, nombre), quality=90)
hist_foto("cargas-11.jpg", "BICIS Y MÁS", "Lo cargamos con cuidado", "h-1214-noche.jpg")
hist_texto("¿TE MUDÁS ANTES", "DE FIN DE AÑO?", "Respondé SÍ o NO por mensaje y te pasamos presupuesto.", "h-1215-pregunta.jpg")
hist_foto("cargas-15.jpg", "NUEVO POST", "Cómo embalar sin romper nada · mirá el feed", "h-1215-noche.jpg")
hist_foto("cargas-19.jpg", "FREEZERS", "También hacemos fletes de equipos grandes", "h-1216-freezer.jpg")
hist_foto("cargas-27.jpg", "CAJA CUBIERTA", "Todo viaja tapado y protegido", "h-1217-noche.jpg")
hist_texto("¿QUÉ ES LO QUE MÁS", "TE PREOCUPA?", "De mudarte, contanos por mensaje: los muebles, la heladera, las cajas…", "h-1218-pregunta.jpg")
hist_foto("cargas-09.jpg", "DE TODO UN POCO", "Cajas, baldes, plantas y lo que haga falta", "h-1219-noche.jpg")
hist_texto("¿TE MUDÁS O", "NECESITÁS UN FLETE?", "Pedí tu presupuesto para la semana que viene.", "h-1220-presupuesto.jpg")
hist_foto("cargas-12.jpg", "MUEBLES", "Bien acomodados y atados", "h-1220-noche.jpg")
print("listo", round(dur, 1))
