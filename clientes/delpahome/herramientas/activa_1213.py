"""Semana muy activa Delpa (13-20/12): 4 reels, 5 piezas de feed y 19 historias extra (para aprobar).
Solo datos del cliente; fotos reales sin patente. Uso: python3 clientes/delpahome/herramientas/activa_1213.py
"""
import os, subprocess, sys, tempfile, json
from PIL import Image, ImageDraw
_aqui = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_aqui, "semana_1214.py"), encoding="utf-8").read()
exec(_src[:_src.index("# ---------- Carrusel")].replace("__file__", repr(os.path.join(_aqui, "semana_1214.py"))))
IMG = os.path.join(C, "img", "1213"); os.makedirs(IMG, exist_ok=True)
exec(_src[_src.index("def hist_foto"):_src.index('hist_foto("cargas-11')])
SOLO = sys.argv[1:]  # "img" o "reels" para generar una parte

def etq(d, txt, y, t=72):
    fo = fit(d, txt, ANTON, t, 940); w = d.textlength(txt, font=fo); s = fo.size
    d.rectangle([60, y - 8, 78 + w + 18, y + s + 14], fill=NAR); d.text((78, y), txt, font=fo, fill=NEG)

# ---------- Reels ----------
def reel(nombre, portada, tomas, cierre, estilo):
    tmp = tempfile.mkdtemp(); partes = []
    def clip(png, dur, k, zoom=True):
        o = os.path.join(tmp, f"c{k:02d}.mp4"); fr = int(dur * 30); z = "1+0.0012*on" if zoom else "1"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(dur), "-vf",
                        f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", o], check=True); partes.append(o)
    im, d = fondo(1080, 1920)
    d.text((60, 560), portada[0], font=fit(d, portada[0], ANTON, 190, 960), fill=BLA)
    d.text((60, 790), portada[1], font=fit(d, portada[1], ANTON, 190, 960), fill=NAR)
    if len(portada) > 2: d.text((60, 1050), portada[2], font=fit(d, portada[2], INTB, 60, 960), fill=BLA)
    p = os.path.join(tmp, "p0.png"); im.save(p); clip(p, 2.3, 0, zoom=False)
    for k, (fn, t) in enumerate(tomas, 1):
        im = foto(fn, 1080, 1920); degrade(im, 560); degrade(im, 260, arriba=True); d = ImageDraw.Draw(im); marca(d)
        etq(d, t, 1620); p = os.path.join(tmp, f"p{k}.png"); im.save(p); clip(p, 2.0, k)
    im, d = fondo(1080, 1920)
    d.text((60, 560), cierre[0], font=fit(d, cierre[0], ANTON, 190, 960), fill=NAR)
    d.text((60, 800), cierre[1], font=fit(d, cierre[1], INTB, 60, 960), fill=BLA)
    d.rectangle([0, 1100, 1080, 1340], fill=NAR); d.text((60, 1130), WA, font=f(ANTON, 160), fill=NEG)
    d.text((60, 1420), "Sede en Caseros · CABA y GBA", font=f(INTB, 44), fill=GRI)
    p = os.path.join(tmp, "pz.png"); im.save(p); clip(p, 3.0, 99, zoom=False)
    dur = 2.3 + 2.0 * len(tomas) + 3.0
    with open(os.path.join(tmp, "l.txt"), "w") as fh: fh.writelines(f"file '{x}'\n" for x in partes)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", os.path.join(tmp, "v.mp4")], check=True)
    subprocess.run([sys.executable, os.path.join(C, "..", "tallerfatima", "herramientas", "musica.py"), os.path.join(tmp, "m.wav"), str(dur), estilo], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "m.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(VID, nombre)], check=True)

if not SOLO or "reels" in SOLO:
    reel("1214-reel-3-errores.mp4", ("3 ERRORES", "AL MUDARTE", "El tercero es el más común ↓"),
         [("cargas-03.jpg", "1. EMPACAR TODO EL ÚLTIMO DÍA"), ("cargas-09.jpg", "2. NO ROTULAR LAS CAJAS"), ("cargas-02.jpg", "3. DEJAR LA HELADERA PARA EL FINAL")],
         ("MUDATE TRANQUILO", "Del resto nos encargamos nosotros"), "energico")
    reel("1215-reel-como-queres.mp4", ("¿CÓMO QUERÉS", "TU FLETE?", "Tenés 3 opciones ↓"),
         [("camion-07.jpg", "SOLO CAMIONETA: CARGÁS VOS"), ("cargas-14.jpg", "CON 1 PEÓN + TU AYUDA"), ("equipo-01.jpg", "CON 2 PEONES")],
         ("VOS ELEGÍS", "Pedí tu presupuesto por WhatsApp"), "pop")
    reel("1219-reel-materiales.mp4", ("NO SOLO", "MUDANZAS", "También llevamos esto ↓"),
         [("cargas-05.jpg", "ESCALERAS"), ("cargas-08.jpg", "ANDAMIOS"), ("cargas-10.jpg", "ESTRUCTURAS"), ("cargas-03.jpg", "CARGAS SUELTAS")],
         ("FLETES", "CABA y GBA"), "urbano")
    reel("1220-reel-entra-todo.mp4", ("¿ENTRA", "TODO?", "Mirá lo que llevamos ↓"),
         [("cargas-15.jpg", "UNA MUDANZA COMPLETA"), ("cargas-24.jpg", "BIEN ATADO"), ("cargas-21.jpg", "DOS FREEZERS"), ("cargas-14.jpg", "TODO A BORDO")],
         ("SÍ, ENTRA", "Escribinos y lo vemos"), "energico")

if not SOLO or "img" in SOLO:
    W, H = 1080, 1350
    def post(fn, t1, t2, nombre):
        im = foto(fn, W, H); degrade(im, 700); degrade(im, 200, arriba=True); d = ImageDraw.Draw(im); marca(d)
        d.text((60, 760), t1, font=fit(d, t1, ANTON, 130, 960), fill=NAR)
        d.text((60, 930), t2, font=fit(d, t2, INTB, 50, 960), fill=BLA)
        d.rectangle([0, H - 150, W, H], fill=NAR); d.text((60, H - 128), "PEDÍ TU PRESUPUESTO POR WHATSAPP", font=f(INTB, 30), fill=NEG)
        d.text((60, H - 90), WA, font=f(ANTON, 58), fill=NEG)
        t = "Sede en Caseros · CABA y GBA"; d.text((W - 60 - d.textlength(t, font=f(INTB, 26)), H - 72), t, font=f(INTB, 26), fill=NEG)
        im.save(os.path.join(IMG, nombre), quality=90)
    post("cargas-27.jpg", "VIAJAN CUBIERTAS", "Tus cosas van tapadas y protegidas", "post-1213-cubiertas.jpg")
    post("cargas-15.jpg", "MUDANZAS", "Casas, departamentos y oficinas", "post-1214-mudanzas.jpg")
    post("cargas-08.jpg", "MATERIALES DE OBRA", "Andamios, escaleras y cargas sueltas", "post-1217-obra.jpg")
    post("equipo-01.jpg", "CON CUIDADO", "Como si fuera nuestro", "post-1218-equipo.jpg")
    # carrusel modalidades (16/12)
    im, d = fondo(W, H)
    d.text((60, 300), "¿CÓMO QUERÉS", font=f(ANTON, 140), fill=BLA); d.text((60, 470), "TU FLETE?", font=f(ANTON, 170), fill=NAR)
    d.text((60, 700), "3 opciones, vos elegís →", font=f(INTB, 50), fill=BLA)
    im.save(os.path.join(IMG, "carrusel-opciones-1.jpg"), quality=90)
    ops = [("camion-07.jpg", "SOLO CAMIONETA", "Cargan y descargan ustedes"), ("cargas-14.jpg", "CON 1 PEÓN", "Más la ayuda de tu gente"),
           ("equipo-01.jpg", "CON 2 PEONES", "Nosotros nos encargamos")]
    for k, (fn, t1, t2) in enumerate(ops, 2):
        im = foto(fn, W, H); degrade(im, 600); degrade(im, 200, arriba=True); d = ImageDraw.Draw(im); marca(d)
        d.text((60, 980), f"OPCIÓN {k - 1}", font=f(INTB, 36), fill=NAR)
        d.text((60, 1030), t1, font=fit(d, t1, ANTON, 120, 960), fill=BLA)
        d.text((60, 1190), t2, font=fit(d, t2, INTB, 50, 960), fill=BLA)
        im.save(os.path.join(IMG, f"carrusel-opciones-{k}.jpg"), quality=90)
    im, d = fondo(W, H)
    d.text((60, 260), "INCLUYE", font=f(ANTON, 160), fill=NAR)
    d.text((60, 470), "Planta baja y ascensor.", font=f(INTB, 52), fill=BLA)
    d.text((60, 545), "Escalera se cotiza aparte.", font=f(INTB, 52), fill=BLA)
    pie(d, W, H); im.save(os.path.join(IMG, "carrusel-opciones-5.jpg"), quality=90)
    # historias
    HF = [("cargas-03.jpg", "CARGAS SUELTAS", "Bolsas, cajas y lo que haya que llevar", "h1213-a"),
          ("equipo-01.jpg", "MANOS A LA OBRA", "Así cargamos", "h1213-c"),
          ("cargas-05.jpg", "ESCALERAS Y MÁS", "También fletes de materiales", "h1214-a"),
          ("cargas-14.jpg", "TODO A BORDO", "Bien acomodado y atado", "h1214-c"),
          ("cargas-08.jpg", "ANDAMIOS", "También materiales de obra", "h1215-a"),
          ("cargas-10.jpg", "ESTRUCTURAS", "Lo que necesites llevar", "h1216-a"),
          ("cargas-21.jpg", "FREEZERS", "Fletes de equipos grandes", "h1217-a"),
          ("cargas-01.jpg", "SILLAS Y ELECTRO", "Todo en un solo viaje", "h1218-a"),
          ("cargas-25.jpg", "MESAS Y SILLAS", "Muebles bien cuidados", "h1219-a"),
          ("cargas-18.jpg", "BIDONES", "Cargas sueltas de todo tipo", "h1220-a")]
    def hist_foto2(fn, t1, t2, n):
        im = foto(fn, 1080, 1920); degrade(im, 900); degrade(im, 280, arriba=True); d = ImageDraw.Draw(im); marca(d)
        etq(d, t1, 1230, 120)
        d.text((60, 1430), t2, font=fit(d, t2, INTB, 54, 960), fill=BLA)
        d.rectangle([0, 1600, 1080, 1780], fill=NAR); d.text((60, 1615), "WA " + WA, font=f(ANTON, 120), fill=NEG)
        im.save(os.path.join(IMG, n + ".jpg"), quality=90)
    for fn, t1, t2, n in HF: hist_foto2(fn, t1, t2, n)
    HT = [("¿MUDANZA", "O FLETE?", "Contanos por mensaje qué tenés que llevar.", "h1213-b"),
          ("ARRANCA", "LA SEMANA", "Pedí tu presupuesto por WhatsApp.", "h1213-d"),
          ("TIP DE HOY", "ROTULÁ", "Cada caja con el ambiente: COCINA, BAÑO, DORMITORIO.", "h1214-b"),
          ("TIP DE HOY", "LA HELADERA", "Vaciala y desconectala el día anterior.", "h1215-b"),
          ("¿SABÍAS QUE", "PODÉS PEDIR SOLO LA CAMIONETA?", "Y cargan ustedes. O sumá 1 o 2 peones.", "h1216-b"),
          ("TIP DE HOY", "BOLSO APARTE", "Documentos, llaves, cargadores y remedios, siempre con vos.", "h1217-b"),
          ("PLANTA BAJA", "Y ASCENSOR INCLUIDOS", "La escalera se cotiza aparte.", "h1218-b"),
          ("TIP DE HOY", "CAJAS CHICAS", "Para lo pesado. Las grandes, para lo liviano.", "h1219-b"),
          ("¿TE MUDÁS", "LA SEMANA QUE VIENE?", "Reservá tu fecha por WhatsApp.", "h1220-b")]
    for t1, t2, t3, n in HT: hist_texto(t1, t2, t3, os.path.join("..", "1213", n + ".jpg"))
print("listo")
