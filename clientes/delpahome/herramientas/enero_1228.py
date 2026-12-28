"""Dos semanas de contenido Delpa (28/12/2026 al 10/1/2027) + sorteo del 13/1.
Por día: 1 reel (19:30), 1 feed (12:30), 4 historias (10:30, 13:00, 17:00, 21:00).
Solo datos del cliente (info/README.md); fotos reales sin patente.
Uso: python3 clientes/delpahome/herramientas/enero_1228.py [img|reels|cola]
"""
import os, sys, json, subprocess, tempfile, datetime
from PIL import Image, ImageDraw
_aqui = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_aqui, "semana_1214.py"), encoding="utf-8").read()
exec(_s[:_s.index("# ---------- Carrusel")].replace("__file__", repr(os.path.join(_aqui, "semana_1214.py"))))
_a = open(os.path.join(_aqui, "activa_1213.py"), encoding="utf-8").read()
exec(_a[_a.index("def etq"):_a.index('if not SOLO or "reels" in SOLO:')])
IMG = os.path.join(C, "img", "enero"); os.makedirs(IMG, exist_ok=True)
SOLO = sys.argv[1:]
W, H = 1080, 1350
REL = "clientes/delpahome/"

# ---------------- REELS ----------------
# (fecha, archivo, portada, tomas, cierre, estilo, texto, voz)
REELS = [
 ("2026-12-29", "e-1229-anio-nuevo.mp4", ("AÑO NUEVO", "CASA NUEVA", "¿Arrancás 2027 mudándote? ↓"),
  [("cargas-15.jpg", "CASAS Y DEPTOS"), ("cargas-24.jpg", "TODO BIEN ATADO"), ("camion-07.jpg", "CAJA CUBIERTA"), ("cargas-14.jpg", "TODO A BORDO")],
  ("RESERVÁ ENERO", "Escribinos y separamos tu fecha"), "pop",
  "Año nuevo, casa nueva 🏠✨\n\n¿Arrancás 2027 mudándote? Reservá tu fecha de enero con tiempo y mudate tranquilo.",
  "¿Arrancás el año en casa nueva? Somos Mudanzas Delpa. Cargamos, llevamos y descargamos todo, y tus cosas viajan cubiertas y protegidas. Trabajamos en Capital y Gran Buenos Aires. Escribinos por WhatsApp y reservá tu fecha de enero con tiempo."),
 ("2026-12-30", "e-1230-pov.mp4", ("POV:", "TE MUDÁS", "y no sabés por dónde empezar ↓"),
  [("cargas-09.jpg", "CAJAS POR TODOS LADOS"), ("cargas-02.jpg", "LA HELADERA SIN DESCONECTAR"), ("cargas-01.jpg", "LAS SILLAS SIN EMBALAR"), ("cargas-15.jpg", "...Y LLEGAMOS NOSOTROS")],
  ("MUDATE TRANQUILO", "Del resto nos encargamos nosotros"), "energico",
  "POV: te mudás y no sabés por dónde empezar 😅\n\nTranqui: del resto nos encargamos nosotros.", None),
 ("2026-12-31", "e-1231-verano.mp4", ("MUDARTE", "CON CALOR", "3 tips para no morir en el intento ↓"),
  [("cargas-03.jpg", "1. ARRANCÁ TEMPRANO"), ("cargas-18.jpg", "2. AGUA A MANO"), ("cargas-24.jpg", "3. LO PESADO, PARA NOSOTROS")],
  ("CAJA CUBIERTA", "Tus cosas viajan tapadas, lejos del sol"), "tranquilo",
  "Mudarte con este calor ☀️ 3 tips:\n\n1️⃣ Arrancá temprano\n2️⃣ Tené agua a mano\n3️⃣ Lo pesado, dejalo para nosotros",
  "Mudarte con este calor no tiene por qué ser un drama. Arrancá temprano, tené agua a mano y dejá lo pesado para nosotros. En Mudanzas Delpa tus cosas viajan en caja cubierta, tapadas y protegidas. Pedí tu presupuesto por WhatsApp."),
 ("2027-01-01", "e-0101-cuenta-regresiva.mp4", ("¡FELIZ 2027!", "Y SE VIENE...", "nuestro primer sorteo ↓"),
  [("camion-07.jpg", "UN FLETE GRATIS"), ("cargas-15.jpg", "3 HORAS DE CAMIONETA"), ("cargas-14.jpg", "SORTEO MARTES 13/1")],
  ("PARTICIPÁ", "Buscá el reel del sorteo en el perfil"), "pop",
  "¡Feliz 2027! 🥂 Arrancamos el año con nuestro primer sorteo: un flete gratis 🚚\n\nBuscá el reel del sorteo en el perfil y participá. Sorteamos el martes 13/1.", None),
 ("2027-01-02", "e-0102-nadie-te-dice.mp4", ("LO QUE NADIE", "TE DICE", "de mudarte ↓"),
  [("cargas-02.jpg", "LA HELADERA, EL DÍA ANTES"), ("cargas-09.jpg", "CAJAS PESADAS = CAJAS CHICAS"), ("cargas-12.jpg", "EL BOLSO, CON VOS")],
  ("DEL RESTO", "nos encargamos nosotros"), "urbano",
  "Lo que nadie te dice de mudarte 🤫\n\n🧊 La heladera se desconecta el día antes\n📦 Lo pesado, en cajas chicas\n🎒 Documentos y cargadores, siempre con vos",
  "Lo que nadie te dice de mudarte... La heladera se desconecta el día anterior. Las cajas pesadas, siempre chicas. Y el bolso con documentos y cargadores, con vos. Del resto nos encargamos nosotros. Mudanzas Delpa, en Capital y Gran Buenos Aires."),
 ("2027-01-03", "e-0103-heladera.mp4", ("LA HELADERA", "EN LA MUDANZA", "Lo que tenés que saber ↓"),
  [("cargas-02.jpg", "VACIALA EL DÍA ANTES"), ("cargas-21.jpg", "DESCONECTALA"), ("cargas-19.jpg", "VIAJA PARADA Y ATADA")],
  ("NOSOTROS LA LLEVAMOS", "Fletes de electrodomésticos"), "energico",
  "La heladera en la mudanza 🧊\n\n✔️ Vaciala y desconectala el día antes\n✔️ Viaja parada y atada\n\nNosotros la llevamos.", None),
 ("2027-01-04", "e-0104-zonas.mp4", ("¿HASTA DÓNDE", "LLEGAN?", "Te contamos ↓"),
  [("camion-07.jpg", "CAPITAL FEDERAL"), ("cargas-15.jpg", "GRAN BUENOS AIRES"), ("cargas-24.jpg", "SEDE EN CASEROS")],
  ("TODO EL AMBA", "Escribinos y lo vemos"), "pop",
  "¿Hasta dónde llegamos? 📍\n\nCapital Federal y Gran Buenos Aires, todo el AMBA. Sede en Caseros.", None),
 ("2027-01-05", "e-0105-oficinas.mp4", ("¿TU OFICINA", "SE MUDA?", "También lo hacemos ↓"),
  [("cargas-01.jpg", "SILLAS"), ("cargas-25.jpg", "MESAS Y ESCRITORIOS"), ("cargas-23.jpg", "TODO EMBALADO")],
  ("MUDANZAS DE OFICINAS", "Capital y Gran Buenos Aires"), "urbano",
  "¿Tu oficina se muda? 🏢\n\nSillas, mesas, escritorios y todo lo que haga falta, bien embalado y atado.",
  "¿Tu oficina se muda? Llevamos sillas, mesas, escritorios y todo lo que haga falta, bien embalado y atado. Nos encargamos del traslado de principio a fin. Mudanzas Delpa, en Capital y Gran Buenos Aires. Escribinos por WhatsApp."),
 ("2027-01-06", "e-0106-reyes.mp4", ("¿LOS REYES", "TE TRAJERON", "algo grande? ↓"),
  [("cargas-13.jpg", "¿UNA BICI?"), ("cargas-02.jpg", "¿UNA HELADERA?"), ("cargas-25.jpg", "¿UNA MESA?")],
  ("TE LO LLEVAMOS", "Fletes en Capital y GBA"), "pop",
  "¿Los Reyes te trajeron algo grande? 👑🎁\n\nBici, heladera, mesa… te lo llevamos.", None),
 ("2027-01-07", "e-0107-sorteo-voz.mp4", ("ATENCIÓN", "SORTEO", "Faltan 6 días ↓"),
  [("camion-07.jpg", "UN FLETE GRATIS"), ("cargas-15.jpg", "SEGUÍ A @DELPAHOME_"), ("cargas-14.jpg", "ETIQUETÁ A 2 AMIGOS")],
  ("MARTES 13/1", "Mucha suerte"), "energico",
  "⏳ Faltan 6 días para nuestro primer sorteo: un flete gratis 🚚\n\nBuscá el reel del sorteo en el perfil y participá.",
  "Atención. El martes trece de enero sorteamos un flete gratis: tres horas de camioneta. Para participar, seguí a Delpa, dale me gusta al reel del sorteo y etiquetá a dos amigos que se muden pronto. ¡Mucha suerte!"),
 ("2027-01-08", "e-0108-con-o-sin.mp4", ("¿CON PEONES", "O SIN?", "Vos elegís ↓"),
  [("camion-07.jpg", "SOLO CAMIONETA"), ("cargas-14.jpg", "CON 1 PEÓN"), ("equipo-01.jpg", "CON 2 PEONES")],
  ("VOS ELEGÍS", "Planta baja y ascensor incluidos"), "urbano",
  "¿Con peones o sin? 🤔\n\nSolo camioneta, con 1 peón o con 2. Planta baja y ascensor incluidos; la escalera se cotiza aparte.", None),
 ("2027-01-09", "e-0109-enero.mp4", ("CHECKLIST", "DE ENERO", "Para tu mudanza ↓"),
  [("cargas-09.jpg", "CAJAS Y CINTA"), ("cargas-03.jpg", "ROTULÁ POR AMBIENTE"), ("cargas-02.jpg", "HELADERA VACÍA"), ("cargas-15.jpg", "¡Y NOS LLAMÁS!")],
  ("MUDATE TRANQUILO", "Reservá tu fecha"), "energico",
  "Checklist de enero para tu mudanza ✅\n\n📦 Cajas y cinta\n🏷️ Rotulá por ambiente\n🧊 Heladera vacía\n📲 ¡Y nos llamás!", None),
 ("2027-01-10", "e-0110-entra.mp4", ("¿ENTRA", "TODO?", "Mirá ↓"),
  [("cargas-24.jpg", "UNA MUDANZA"), ("cargas-21.jpg", "FREEZERS"), ("cargas-05.jpg", "ESCALERAS"), ("cargas-14.jpg", "SÍ, ENTRA")],
  ("ESCRIBINOS", "y lo vemos juntos"), "pop",
  "¿Entra todo? Mirá lo que llevamos 📦\n\nMudanzas, freezers, escaleras… Escribinos y lo vemos.", None),
]

# ---------------- FEED ----------------
def post(fn, t1, t2, nombre):
    im = foto(fn, W, H); degrade(im, 800); degrade(im, 800); degrade(im, 200, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etq(d, t1, 790, 110)
    d.text((60, 950), t2, font=fit(d, t2, INTB, 52, 960), fill=BLA)
    pie(d, W, H); im.save(os.path.join(IMG, nombre), quality=90)
def placa(t1, t2, t3, nombre):
    im, d = fondo(W, H)
    d.text((60, 300), t1, font=fit(d, t1, ANTON, 170, 960), fill=BLA)
    d.text((60, 520), t2, font=fit(d, t2, ANTON, 170, 960), fill=NAR)
    for j, l in enumerate(wrap(d, t3, f(INTB, 52), 960)): d.text((60, 780 + j * 70), l, font=f(INTB, 52), fill=BLA)
    pie(d, W, H); im.save(os.path.join(IMG, nombre), quality=90)
def carrusel(nombre, portada_fn, t1, t2, slides, cierre):
    out = []
    im = foto(portada_fn, W, H); degrade(im, 760); d = ImageDraw.Draw(im); marca(d)
    d.text((60, 760), t1, font=fit(d, t1, ANTON, 140, 960), fill=BLA); d.text((60, 920), t2, font=fit(d, t2, ANTON, 140, 960), fill=NAR)
    d.text((60, 1120), "Deslizá →", font=f(INTB, 46), fill=BLA)
    p = os.path.join(IMG, f"{nombre}-1.jpg"); im.save(p, quality=90); out.append(p)
    for k, (tt, items) in enumerate(slides, 2):
        lista_slide(nombre.upper().replace("-", " "), f"{k - 1}", tt, items, k, len(slides) + 2).save(os.path.join(IMG, f"{nombre}-{k}.jpg"), quality=90)
        out.append(os.path.join(IMG, f"{nombre}-{k}.jpg"))
    im, d = fondo(W, H); d.text((60, 300), cierre[0], font=fit(d, cierre[0], ANTON, 160, 960), fill=NAR)
    d.text((60, 520), cierre[1], font=fit(d, cierre[1], INTB, 52, 960), fill=BLA); pie(d, W, H)
    p = os.path.join(IMG, f"{nombre}-{len(slides) + 2}.jpg"); im.save(p, quality=90); out.append(p)
    return out

FEED = [  # (fecha, tipo, nombre/función, texto)
 ("2026-12-28", "POST", lambda: post("cargas-24.jpg", "CERRAMOS EL AÑO", "Y arrancamos 2027 con todo", "f-1228.jpg"), "f-1228.jpg",
  "Cerramos el año cargando 🚚 y arrancamos 2027 con todo.\n\n¿Te mudás en enero? Reservá tu fecha con tiempo."),
 ("2026-12-29", "CARRUSEL", lambda: carrusel("verano", "cargas-03.jpg", "MUDARTE", "EN VERANO", [
   ("ARRANCÁ TEMPRANO", ["Las primeras horas son las más frescas.", "Tené todo embalado la noche anterior."]),
   ("AGUA Y SOMBRA", ["Agua a mano para todos.", "Lo delicado, lejos del sol."]),
   ("LO PESADO", ["Heladera, lavarropas, muebles: dejalo para el flete.", "Cuidate la espalda."])], ("CAJA CUBIERTA", "Tus cosas viajan tapadas")), "verano",
  "Mudarte en verano ☀️ Guardalo para tu mudanza 📌"),
 ("2026-12-30", "POST", lambda: post("cargas-15.jpg", "RESERVÁ ENERO", "Separá tu fecha con tiempo", "f-1230.jpg"), "f-1230.jpg",
  "¿Te mudás en enero? 🗓️ Reservá tu fecha con tiempo y mudate tranquilo."),
 ("2026-12-31", "POST", lambda: placa("GRACIAS", "2026", "Por confiarnos tus mudanzas y fletes. ¡Nos vemos en 2027!", "f-1231.jpg"), "f-1231.jpg",
  "Gracias por confiarnos tus mudanzas y fletes este 2026 🧡 ¡Nos vemos en 2027!"),
 ("2027-01-01", "POST", lambda: placa("¡FELIZ", "2027!", "Que este año te mudes tranquilo. Del resto nos encargamos nosotros.", "f-0101.jpg"), "f-0101.jpg",
  "¡Feliz 2027! 🥂 Que este año te mudes tranquilo."),
 ("2027-01-02", "CARRUSEL", lambda: carrusel("bolso", "cargas-12.jpg", "EL BOLSO", "DE MUDANZA", [
   ("DOCUMENTOS", ["DNI, contratos y papeles importantes.", "Nunca en una caja."]),
   ("LO DEL DÍA", ["Cargadores, remedios y llaves.", "Una muda de ropa."]),
   ("PARA LA PRIMERA NOCHE", ["Sábanas, toallas y algo para comer.", "Así no abrís todas las cajas."])], ("Y LO DEMÁS", "lo llevamos nosotros")), "bolso",
  "El bolso de mudanza: lo que tiene que ir con vos 🎒 Guardalo 📌"),
 ("2027-01-03", "POST", lambda: post("cargas-19.jpg", "FREEZERS Y HELADERAS", "Fletes de equipos grandes", "f-0103.jpg"), "f-0103.jpg",
  "Freezers, heladeras y equipos grandes 🧊 También los llevamos."),
 ("2027-01-04", "CARRUSEL", lambda: carrusel("oficina", "cargas-01.jpg", "MUDANZA", "DE OFICINA", [
   ("1. INVENTARIO", ["Listá muebles, equipos y archivos.", "Marcá qué va y qué no."]),
   ("2. EMBALAJE", ["Cables en bolsas rotuladas.", "Papeles en cajas chicas."]),
   ("3. EL DÍA", ["Dejá el paso libre.", "Nosotros cargamos y llevamos."])], ("¿TU OFICINA SE MUDA?", "Escribinos")), "oficina",
  "Mudanza de oficina en 3 pasos 🏢"),
 ("2027-01-05", "POST", lambda: placa("FALTAN", "8 DÍAS", "Para nuestro primer sorteo: un flete gratis. Buscá el reel en el perfil.", "f-0105.jpg"), "f-0105.jpg",
  "⏳ Faltan 8 días para el sorteo de un flete gratis. Buscá el reel del sorteo y participá."),
 ("2027-01-06", "POST", lambda: post("cargas-13.jpg", "¿TE TRAJERON ALGO?", "Si es grande, te lo llevamos", "f-0106.jpg"), "f-0106.jpg",
  "¿Los Reyes te trajeron algo grande? 👑 Te lo llevamos."),
 ("2027-01-07", "CARRUSEL", lambda: carrusel("faq2", "camion-07.jpg", "PREGUNTAS", "FRECUENTES", [
   ("¿SOLO LA CAMIONETA?", ["Sí: podés pedir solo la camioneta.", "O sumar 1 o 2 peones."]),
   ("¿ESCALERA?", ["Planta baja y ascensor, incluidos.", "La escalera se cotiza aparte."]),
   ("¿A DÓNDE VAN?", ["Capital Federal y Gran Buenos Aires.", "Sede en Caseros."])], ("¿OTRA DUDA?", "Escribinos por WhatsApp")), "faq2",
  "Preguntas frecuentes 🙋 ¿Otra duda? Escribinos."),
 ("2027-01-08", "POST", lambda: post("cargas-21.jpg", "ELECTRODOMÉSTICOS", "Bien atados, de puerta a puerta", "f-0108.jpg"), "f-0108.jpg",
  "Electrodomésticos bien atados, de puerta a puerta 🚚"),
 ("2027-01-09", "POST", lambda: post("cargas-25.jpg", "MUEBLES", "Mesas, sillas y todo lo que haga falta", "f-0109.jpg"), "f-0109.jpg",
  "Muebles, mesas y sillas 🪑 Bien acomodados y atados."),
 ("2027-01-10", "POST", lambda: placa("ÚLTIMOS", "3 DÍAS", "Para participar del sorteo de un flete gratis. El martes 13/1 sorteamos.", "f-0110.jpg"), "f-0110.jpg",
  "⏳ Últimos 3 días para participar del sorteo de un flete gratis 🚚 El martes 13/1 sorteamos."),
]

# ---------------- HISTORIAS ----------------
TIPS = ["Rotulá cada caja con el ambiente.", "Lo pesado, en cajas chicas.", "Vaciá la heladera el día antes.", "Bolso aparte con documentos y cargadores.",
        "Cinta en cruz en espejos y cuadros.", "La tele siempre parada.", "Dejá libre el paso a la puerta.", "Avisá en el edificio si hay que reservar ascensor.",
        "Platos parados, como discos.", "Fotografiá cómo están conectados los cables.", "Separá lo que no llevás antes de empacar.",
        "Arrancá temprano si hace calor.", "Tené agua a mano.", "Sábanas y toallas en una caja aparte para la primera noche."]
FOTOS = [("cargas-15.jpg", "MUDANZA COMPLETA", "Bien acomodada"), ("cargas-24.jpg", "TODO ATADO", "Viaja firme"), ("cargas-02.jpg", "ELECTRO", "Heladera y lavarropas"),
         ("cargas-13.jpg", "BICIS", "También las llevamos"), ("cargas-21.jpg", "FREEZERS", "Equipos grandes"), ("cargas-05.jpg", "ESCALERAS", "Materiales de obra"),
         ("cargas-08.jpg", "ANDAMIOS", "Cargas pesadas"), ("cargas-25.jpg", "MUEBLES", "Mesas y sillas"), ("cargas-01.jpg", "SILLAS", "Embaladas"),
         ("cargas-09.jpg", "DE TODO", "Cajas, baldes y más"), ("cargas-14.jpg", "A BORDO", "Todo en un viaje"), ("cargas-19.jpg", "CON CUIDADO", "Como si fuera nuestro"),
         ("cargas-18.jpg", "BIDONES", "Cargas sueltas"), ("equipo-01.jpg", "EQUIPO DELPA", "Manos a la obra")]
PREG = [("¿TE MUDÁS", "EN ENERO?", "Contanos por mensaje y reservamos tu fecha."), ("¿MUDANZA", "O FLETE?", "Decinos qué tenés que llevar."),
        ("¿QUÉ TE", "PREOCUPA?", "De mudarte: contanos por mensaje."), ("¿CON PEONES", "O SIN?", "Vos elegís: solo camioneta, 1 o 2 peones.")]

def hfoto(fn, t1, t2, n):
    im = foto(fn, 1080, 1920); degrade(im, 900); degrade(im, 280, arriba=True); d = ImageDraw.Draw(im); marca(d)
    etq(d, t1, 1230, 120); d.text((60, 1430), t2, font=fit(d, t2, INTB, 54, 960), fill=BLA)
    d.rectangle([0, 1600, 1080, 1780], fill=NAR); d.text((60, 1615), "WA " + WA, font=f(ANTON, 120), fill=NEG)
    im.save(os.path.join(IMG, n), quality=90)
def htexto(t1, t2, t3, n, wa=True):
    im, d = fondo(1080, 1920)
    d.text((60, 520), t1, font=fit(d, t1, ANTON, 170, 960), fill=BLA)
    d.text((60, 730), t2, font=fit(d, t2, ANTON, 190, 960), fill=NAR)
    for j, l in enumerate(wrap(d, t3, f(INTB, 56), 960)): d.text((60, 1010 + j * 74), l, font=f(INTB, 56), fill=BLA)
    if wa: d.rectangle([0, 1450, 1080, 1630], fill=NAR); d.text((60, 1465), "WA " + WA, font=f(ANTON, 120), fill=NEG)
    im.save(os.path.join(IMG, n), quality=90)

SORTEO = datetime.date(2027, 1, 13)
dias = [datetime.date(2026, 12, 28) + datetime.timedelta(days=i) for i in range(14)]  # 28/12 .. 10/1
HIST = []  # (fecha hora, archivo)
for i, dd in enumerate(dias):
    k = dd.strftime("%m%d")
    if i > 0: HIST.append((f"{dd} 10:30", f"h-{k}-tip.jpg", ("tip", "TIP DE HOY", TIPS[i % len(TIPS)])))
    HIST.append((f"{dd} 13:00", f"h-{k}-foto.jpg", ("foto",) + FOTOS[i % len(FOTOS)]))
    falta = (SORTEO - dd).days
    HIST.append((f"{dd} 17:00", f"h-{k}-sorteo.jpg", ("sorteo", falta)))
    HIST.append((f"{dd} 21:00", f"h-{k}-preg.jpg", ("preg",) + PREG[i % len(PREG)]))
# 11 y 12: cuenta regresiva; 13: hoy sorteamos (historia existente)
for dd in (datetime.date(2027, 1, 11), datetime.date(2027, 1, 12)):
    HIST.append((f"{dd} 13:00", f"h-{dd.strftime('%m%d')}-sorteo.jpg", ("sorteo", (SORTEO - dd).days)))

if not SOLO or "img" in SOLO:
    for _, fn, _, _, _ in []: pass
    for fe, tipo, fun, nom, txt in FEED: fun()
    for fe, n, spec in HIST:
        if spec[0] == "tip": htexto(spec[1], "", spec[2], n) if False else htexto("TIP", "DE HOY", spec[2], n)
        elif spec[0] == "foto": hfoto(spec[1], spec[2], spec[3], n)
        elif spec[0] == "preg": htexto(spec[1], spec[2], spec[3], n)
        else:
            fa = spec[1]
            htexto("FALTAN" if fa > 1 else "FALTA", f"{fa} DÍAS" if fa > 1 else "1 DÍA", "Para el sorteo de un flete gratis. Buscá el reel del sorteo en el perfil y participá.", n, wa=False)
    print("imagenes ok")

if not SOLO or "reels" in SOLO:
    for fe, arch, port, tomas, cierre, est, txt, voz in REELS:
        if not os.path.exists(os.path.join(VID, arch)):
            reel(arch, port, tomas, cierre, est); print("reel", arch)

if not SOLO or "cola" in SOLO:
    HT = "\n\n📲 Presupuesto por WhatsApp: 11 3156-7291\n📍 Sede en Caseros · CABA y GBA\n\n#MudanzasDelpa #Fletes #Mudanzas #FletesCABA #FletesGBA #MudanzasCABA #MudanzasGBA #Caseros #TresDeFebrero"
    items, pedidos = [], []
    for fe, arch, port, tomas, cierre, est, txt, voz in REELS:
        m = REL + "videos/" + arch
        if voz:
            out = m.replace(".mp4", "-voz.mp4"); pedidos.append({"video": m, "salida": out, "texto": voz, "velocidad": 0.92}); m = out
        items.append({"id": "e-reel-" + fe, "tipo": "REEL", "fecha": fe + " 19:30", "media": [m], "texto": txt + HT})
    for fe, tipo, fun, nom, txt in FEED:
        if tipo == "CARRUSEL":
            n = len([x for x in os.listdir(IMG) if x.startswith(nom + "-")])
            media = [REL + f"img/enero/{nom}-{i}.jpg" for i in range(1, n + 1)]
        else: media = [REL + "img/enero/" + nom]
        items.append({"id": "e-feed-" + fe, "tipo": tipo, "fecha": fe + (" 16:00" if fe == "2026-12-28" else " 12:30"), "media": media, "texto": txt + HT})
    for fe, n, spec in HIST:
        if fe < "2026-12-28 14:30": continue
        items.append({"id": "e-h-" + n[2:-4], "tipo": "STORY", "fecha": fe, "media": [REL + "img/enero/" + n], "texto": ""})
    json.dump({"items": items, "voz": pedidos}, open("/tmp/enero_items.json", "w"), ensure_ascii=False, indent=1)
    print("cola", len(items), "voz", len(pedidos))
