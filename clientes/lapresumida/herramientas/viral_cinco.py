"""5 reels copiando formatos que funcionan en IG de fábricas de pastas (dic 2026), con fotos de La Presumida.
pedido: @rogeliopastas "Cuando el cliente que hace pedidos grandes nos escribe" (399K likes)
hambre: @somoslaespecial "Nunca más digas tengo hambre y que te respondan hay frutas en la heladera"
etiqueta: @rodriguezgalati "Etiquetá a tus amigos que les gusta la pasta" (45K likes, 755 comentarios)
tips: @ilpiatto.fabricadepastas formato educativo "¿Sabías...?" (se guarda y se comparte)
liviano: humor expectativa vs realidad
Uso: python3 viral_cinco.py [clave ...] -> videos/viral-<clave>.mp4 (+ -mudo, -portada)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import cargar, W, H, FPS, BORDO as TERRA, MOSTAZA, CREMA, TX, fondo_club, logo_club
from semana import B, serif, sans
from viral_serie import texto, tenir, cierre

F = lambda n: f"fotos/redes/{n}.jpg"
# cada paso: ("foto", foto, [(texto, y, tamaño, itálica)], segundos)  |  ("chat", [(lado, texto)], segundos)
SERIE = {
 "pedido": [("foto", "plancha-blanca", [("Cuando la clienta del\npedido grande nos escribe\nel 23 de diciembre", 700, 96, False)], 2.6),
            ("foto", "plancha-verde", [("¡Todos a sus puestos!", 820, 100, True)], 0.7),
            ("foto", "raviolones-tres-masas", [("Más masa", 820, 110, True)], 0.6),
            ("foto", "cintas-nido", [("MÁS MASA", 820, 130, False)], 0.6),
            ("foto", "noquis-papa", [("Ñoquis también", 820, 110, True)], 0.6),
            ("foto", "ravioles-tricolor", [("¿Y los sorrentinos?", 820, 100, True)], 0.7),
            ("foto", "tortelletis", [("Listo. Llegamos.", 800, 120, False)], 1.4),
            ("foto", "plato-ravioles-tuco-3", [("Encargá con tiempo\npara las fiestas", 760, 100, True)], 2.2)],
 "hambre": [("chat", [("der", "Ma, tengo hambre"), ("izq", "Hay frutas en la heladera"), ("der", "...")], 4.2),
            ("foto", "plato-ravioles-tuco-3", [("Nunca más.", 760, 150, True)], 1.8),
            ("foto", "plato-noquis-tuco", [("Pasta fresca, lista\npara llevar", 760, 100, False)], 2.0),
            ("foto", "raviolon-verdura", [("Pasá por La Presumida", 800, 96, True)], 1.8)],
 "etiqueta": [("foto", "plancha-verde", [("Etiquetá a ese amigo\nque...", 760, 118, False)], 2.0),
              ("foto", "plato-noquis-tuco", [("dice \"un plato nomás\"\ny repite tres", 760, 96, True)], 2.0),
              ("foto", "plato-ravioles-verdes-arriba", [("le pone queso hasta que\nno se ve la pasta", 760, 92, True)], 2.0),
              ("foto", "plato-ravioles-tuco-2", [("moja pan en el tuco\nantes de que llegue la pasta", 760, 86, True)], 2.0),
              ("foto", "ravioles-huevo", [("pide ensalada\ny se come tus ravioles", 760, 92, True)], 2.0),
              ("foto", "cintas-nido", [("Etiquetalo\nen comentarios", 780, 120, False)], 2.0)],
 "tips": [("foto", "raviolon-masa-verde", [("3 errores al cocinar\nravioles", 700, 112, False), ("(y cómo evitarlos)", 1000, 76, True)], 2.4),
          ("foto", "plancha-blanca", [("1. Poca agua", 640, 110, False), ("Mucha agua, bien hirviendo\ny con sal", 920, 78, True)], 2.8),
          ("foto", "raviolon-jamon-ricota", [("2. Revolver fuerte", 640, 104, False), ("Movelos suave,\ncon cuchara de madera", 920, 80, True)], 2.8),
          ("foto", "plato-ravioles-tuco", [("3. Dejarlos de más", 640, 104, False), ("Cuando flotan, probalos\ny sacalos", 920, 80, True)], 2.8),
          ("foto", "raviolones-tres-masas", [("Guardalo para\nel domingo", 780, 120, False)], 2.0)],
 "navidad": [("fiesta_txt", ["Ya podés encargar", "tu mesa", "de Navidad"], None, 2.4),
             ("fiesta", "fiestas/matambre", "Matambre", 2.0),
             ("fiesta", "fiestas/matambre-pizza", "Matambre a la pizza", 2.0),
             ("fiesta", "fiestas/vitel-tone", "Vitel toné", 2.0),
             ("fiesta", "fiestas/lengua", "Lengua a la vinagreta", 2.0),
             ("fiesta", "fiestas/arrollado-plato", "Arrollado", 1.8),
             ("fiesta", "fiestas/arrollado-atun", "Arrollado de atún", 1.8),
             ("fiesta_txt", ["Matambre", "Vitel toné", "Lengua", "Ensalada rusa", "Arrollado", "¡y más!"], None, 3.2),
             ("fiesta_txt", ["Encargá", "con tiempo"], "En el local o por WhatsApp", 2.6)],
 "menu": [("fiesta_txt", ["Tu menú de fiestas,", "resuelto"], None, 2.2),
          ("fiesta", "fiestas/matambre", "Matambre", 1.7),
          ("fiesta", "fiestas/vitel-tone", "Vitel toné", 1.7),
          ("fiesta", "fiestas/arrollado-plato", "Arrollado primavera", 1.7),
          ("fiesta", "fiestas/arrollado-atun", "Arrollado de atún", 1.7),
          ("fiesta", "fiestas/lengua", "Lengua a la vinagreta", 1.7),
          ("fiesta", "sesion/LaPresumida_Producto_008", "Lasaña para el 25", 1.7),
          ("fiesta_txt", ["Encargá", "con tiempo"], "En el local o por WhatsApp", 2.2),
          ("fiesta_txt", ["24 y 31", "cerramos", "a las 15:30"], "Florida · Beccar", 3.2)],
 "horario": [("fiesta_big", ["Hacé tu pedido", "con", "anticipación"], "Fiestas en La Presumida", 3.2),
             ("fiesta", "fiestas/matambre", "24 y 31 de diciembre", 1.8),
             ("fiesta_txt", ["24 y 31", "cerramos", "a las 15:30"], "Florida · Beccar", 3.0),
             ("fiesta", "fiestas/vitel-tone", "Encargá con tiempo", 1.8),
             ("fiesta_txt", ["Pedí en el local", "o por WhatsApp"], None, 2.4),
             ("fiesta_txt", ["¡Felices Fiestas!"], "Te esperamos en La Presumida", 2.2)],
 "mesa": [("fiesta_big", ["Tu mesa", "de fiestas,", "sin cocinar"], "La Presumida · Florida · Beccar", 2.8),
          ("fiesta", "sesion/LaPresumida_Producto_009", "Matambre casero", 1.8),
          ("fiesta", "sesion/LaPresumida_Producto_010", "Arrollados y ensaladas", 1.8),
          ("fiesta", "fiestas/matambre-pizza", "Matambre a la pizza", 1.8),
          ("fiesta", "sesion/LaPresumida_Producto_011", "Ensaladas frescas", 1.8),
          ("fiesta", "fiestas/vitel-tone", "Vitel toné", 1.8),
          ("fiesta", "fiestas/lengua", "Lengua a la vinagreta", 1.8),
          ("fiesta_txt", ["Vos poné la mesa,", "nosotros", "la comida"], None, 2.6),
          ("fiesta_txt", ["Encargá", "con tiempo"], "En el local o por WhatsApp", 2.2),
          ("fiesta_txt", ["24 y 31", "cerramos", "a las 15:30"], "Florida · Beccar", 2.8)],
 "pasos": [("fiesta_big", ["Tu pedido", "de fiestas", "en 3 pasos"], "Así de fácil", 2.6),
           ("fiesta_txt", ["Paso 1", "Elegí"], "Matambre, vitel toné, arrollados y más", 2.2),
           ("fiesta", "fiestas/matambre", "Matambre", 1.5),
           ("fiesta", "fiestas/arrollado-plato", "Arrollado primavera", 1.5),
           ("fiesta_txt", ["Paso 2", "Encargá"], "En el local o por WhatsApp", 2.4),
           ("fiesta_txt", ["Paso 3", "Retirá"], "24 y 31 hasta las 15:30", 2.4),
           ("fiesta", "fiestas/vitel-tone", "¡Y a disfrutar!", 1.6),
           ("fiesta_txt", ["Hacé tu pedido", "con anticipación"], "Florida · Beccar", 2.8)],
 "el25": [("fiesta_big", ["¿Y el 25", "al mediodía?"], "Resuelto también", 2.6),
          ("fiesta", "sesion/LaPresumida_Producto_019", "Lasaña", 1.8),
          ("fiesta", "sesion/LaPresumida_Producto_0181", "Pastas con bolognesa", 1.8),
          ("fiesta", "sesion/LaPresumida_Producto_002", "Ñoquis", 1.8),
          ("fiesta", "sesion/LaPresumida_Producto_020", "Pappardelle", 1.8),
          ("fiesta_txt", ["Pastas frescas", "para el 25", "y el 1°"], "Hechas por nosotros", 2.6),
          ("fiesta_txt", ["Encargá", "con tiempo"], "En el local o por WhatsApp", 2.2),
          ("fiesta_txt", ["24 y 31", "cerramos", "a las 15:30"], "Florida · Beccar", 2.8)],
 "quientrae": [("fiesta_big", ["¿Quién trae", "qué", "en Navidad?"], "Grupo Familia", 2.4),
               ("chat_fiesta", [("izq", "¿Quién trae el matambre?"), ("der", "Yo me encargo"), ("izq", "¿Lo hacés vos?"), ("der", "Obvio...")], 5.0),
               ("fiesta", "fiestas/matambre", "(lo encargó en La Presumida)", 2.0),
               ("chat_fiesta", [("izq", "¿Y el vitel toné?"), ("der", "También me encargo")], 3.2),
               ("fiesta", "fiestas/vitel-tone", "(también de La Presumida)", 2.0),
               ("fiesta_txt", ["Quedá como", "un genio", "estas fiestas"], None, 2.4),
               ("fiesta_txt", ["Encargá", "con tiempo"], "En el local o por WhatsApp", 2.2),
               ("fiesta_txt", ["24 y 31", "cerramos", "a las 15:30"], "Florida · Beccar", 2.8)],
 "sorteo": [("fiesta_big", ["¡Sorteo", "navideño!"], "La Presumida · Florida · Beccar", 3.0),
            ("fiesta_txt", ["Paso 1", "Comprá"], "en el local", 2.2),
            ("fiesta", "fiestas/matambre", "Comprá en el local", 1.6),
            ("fiesta_txt", ["Paso 2", "Completá", "tus datos"], "en el local", 2.4),
            ("fiesta_txt", ["Paso 3", "Vení el 24"], "Tenés que estar presente", 2.6),
            ("fiesta_txt", ["Sorteo 24/12", "Beccar 9 h", "Florida 11 h"], "¡Hay que estar en el local!", 3.4),
            ("fiesta_txt", ["¡Te esperamos!"], "Felices Fiestas", 2.4)],
 "sorteopaz": [("fiesta_big", ["¡Sorteo", "navideño!"], "Pastas Paz · Olivos", 3.0),
            ("fiesta_txt", ["Paso 1", "Comprá"], "en el local", 2.2),
            ("fiesta", "fiestas/matambre", "Comprá en el local", 1.6),
            ("fiesta_txt", ["Paso 2", "Completá", "tus datos"], "en el local", 2.4),
            ("fiesta_txt", ["Paso 3", "Vení el 24"], "Tenés que estar presente", 2.6),
            ("fiesta_txt", ["Sorteo 24/12", "13 h", "en Olivos"], "Gutiérrez 1186 · ¡hay que estar!", 3.4),
            ("fiesta_txt", ["¡Te esperamos!"], "Felices Fiestas", 2.4)],
 "faltan": [("tarjeta", ["Faltan dos semanas", "para Navidad"], 2.2),
            ("foto", "../sesion/LaPresumida_Producto_005", [("Vos: \"todavía\nhay tiempo\"", 760, 110, True)], 2.2),
            ("foto", "../sesion/LaPresumida_Producto_013", [("El 23 a la noche:", 800, 110, False)], 1.6),
            ("foto", "../sesion/LaPresumida_Producto_008", [("¿Queda lasaña?", 820, 104, True)], 0.9),
            ("foto", "../sesion/LaPresumida_Producto_002", [("¿Y ñoquis?", 820, 110, True)], 0.9),
            ("foto", "../sesion/LaPresumida_Producto_0181", [("¿¡Cómo que\nno hay más!?", 780, 120, False)], 1.4),
            ("foto", "../sesion/LaPresumida_Producto_003", [("Encargá ahora", 760, 120, False), ("y llegá tranqui al 24", 960, 84, True)], 2.6)],
 "liviano": [("foto", "noquis-espinaca", [("Lo que digo:", 600, 90, True), ("\"Hoy como liviano\"", 800, 110, False)], 2.2),
             ("foto", "plato-ravioles-tuco", [("Lo que pasa:", 760, 120, True)], 1.6),
             ("foto", "plato-noquis-tuco", [("Lo que pasa después:", 760, 110, True)], 1.6),
             ("foto", "raviolon-salmon-corte", [("Postre: un raviolón\nde salmón", 760, 100, False)], 1.8),
             ("foto", "ravioles-tricolor", [("¿A quién le pasa?", 800, 120, False)], 2.0)],
}


_FONDO_FIESTA = None
TEMA = os.environ.get("LP_TEMA", "")
if TEMA == "rosa":
    ORO_F, CARTA_F, TIT_F, TERRA = (206, 146, 136), (255, 246, 244), (125, 40, 85), (168, 58, 98)
    _GRAD = lambda k: (int(222 - 100 * k), int(150 - 105 * k), int(165 - 85 * k))
    _LUCES = [(255, 220, 210), (255, 190, 200), (255, 240, 225), (240, 200, 150)]
else:
    ORO_F, CARTA_F, TIT_F = (214, 175, 92), (250, 243, 230), (240, 205, 130)
    _GRAD = lambda k: (int(22 + 80 * k), int(52 - 30 * k), int(36 - 10 * k))
    _LUCES = [(255, 200, 110), (255, 170, 80), (255, 230, 170), (230, 90, 70)]


def fondo_fiesta():
    """Fondo de fiestas: degradé verde pino a bordó, luces doradas desenfocadas y destellos."""
    global _FONDO_FIESTA
    if _FONDO_FIESTA is None:
        import random
        from PIL import ImageFilter
        r = random.Random(7)
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        for y in range(H):
            k = y / H; d.line((0, y, W, y), fill=_GRAD(k))
        luz = Image.new("RGB", (W, H), (0, 0, 0)); dl = ImageDraw.Draw(luz)
        for _ in range(70):
            x, y, rr = r.randint(0, W), r.randint(0, H), r.randint(18, 70)
            c = r.choice(_LUCES)
            dl.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        luz = luz.filter(ImageFilter.GaussianBlur(14))
        im = Image.blend(im, Image.eval(Image.merge("RGB", [a.point(lambda v: v) for a in luz.split()]), lambda v: v), 0.0)
        from PIL import ImageChops
        im = ImageChops.add(im, luz.point(lambda v: int(v * (0.38 if TEMA == "rosa" else 0.55))))
        d = ImageDraw.Draw(im)
        for _ in range(120):
            x, y = r.randint(0, W), r.randint(0, H); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 245, 220))
        _FONDO_FIESTA = im
    return _FONDO_FIESTA.copy()


def tarjeta_fiesta(foto, label):
    from PIL import ImageFilter
    base = fondo_fiesta(); dd = ImageDraw.Draw(base)
    ph = Image.open(os.path.join(B, f"fotos/{foto}.jpg")).convert("RGB")
    bb = ph.convert("L").point(lambda v: 255 if v < 228 else 0).getbbox()  # recorta el fondo blanco
    if bb:
        pad = 40; ph = ph.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(ph.width, bb[2] + pad), min(ph.height, bb[3] + pad)))
    k = min((W - 200) / ph.width, 1150 / ph.height); ph = ph.resize((int(ph.width * k), int(ph.height * k)), Image.LANCZOS)
    x0, y0 = (W - ph.width) // 2, 300 + (1150 - ph.height) // 2
    sombra = Image.new("L", (W, H), 0); ImageDraw.Draw(sombra).rounded_rectangle((x0 - 10, y0 + 10, x0 + ph.width + 30, y0 + ph.height + 40), 40, fill=170)
    base.paste((10, 15, 10), mask=sombra.filter(ImageFilter.GaussianBlur(25)))
    dd = ImageDraw.Draw(base)
    dd.rounded_rectangle((x0 - 18, y0 - 18, x0 + ph.width + 18, y0 + ph.height + 18), 40, fill=CARTA_F, outline=ORO_F, width=8)
    m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ph.width, ph.height), 28, fill=255)
    base.paste(ph, (x0, y0), m)
    f = serif(76, 650, it=True); t = "Felices Fiestas"; w = dd.textlength(t, font=f); dd.text(((W - w) / 2, 150), t, font=f, fill=TIT_F)
    for cx in ((W - w) / 2 - 50, (W + w) / 2 + 50):
        dd.ellipse((cx - 11, 192, cx + 11, 214), fill=ORO_F)
    fl = serif(min(104, int(2300 / max(1, len(label)))), 700, it=True); w = dd.textlength(label, font=fl)
    yb = min(H - 260, y0 + ph.height + 70)
    dd.rounded_rectangle(((W - w) / 2 - 50, yb - 10, (W + w) / 2 + 50, yb + 140), 70, fill=CARTA_F, outline=ORO_F, width=6)
    dd.text(((W - w) / 2, yb), label, font=fl, fill=TERRA)
    return base


def texto_fiesta(lineas, sub=None, grande=False):
    base = fondo_fiesta(); dd = ImageDraw.Draw(base)
    logo_club(base, W // 2, 470, 260)
    tam = 118 if len(lineas) <= 3 else (96 if len(lineas) <= 5 else 88)
    if grande:
        return titulo_fiesta(base, dd, lineas, sub)
    alto = len(lineas) * int(tam * 1.3); y = 960 - alto // 2 + 80
    dd.rounded_rectangle((90, y - 70, W - 90, y + alto + (140 if sub else 40)), 50, fill=CARTA_F, outline=ORO_F, width=8)
    for k, t in enumerate(lineas):
        f = serif(min(tam, int(1650 / max(1, len(t)))), 700, it=(t.startswith("¡"))); w = dd.textlength(t, font=f)
        dd.text(((W - w) / 2, y + k * int(tam * 1.3)), t, font=f, fill=TERRA)
    if sub:
        f = sans(min(54, int(1650 / max(1, len(sub)))), "Medium"); w = dd.textlength(sub, font=f); dd.text(((W - w) / 2, y + alto + 20), sub, font=f, fill=TX)
    f = serif(76, 650, it=True); t = "Felices Fiestas"; w = dd.textlength(t, font=f); dd.text(((W - w) / 2, 150), t, font=f, fill=TIT_F)
    return base


def titulo_fiesta(base, dd, lineas, sub):
    ORO = ORO_F
    tams = [min(165, int(1800 / max(1, len(t)))) for t in lineas]
    tams = [92 if t == "con" else z for t, z in zip(lineas, tams)]
    alto = sum(int(z * 1.18) for z in tams); y = 1010 - alto // 2
    dd.rounded_rectangle((70, y - 110, W - 70, y + alto + 190), 56, fill=CARTA_F, outline=ORO, width=10)
    dd.rounded_rectangle((96, y - 84, W - 96, y + alto + 164), 42, outline=ORO, width=3)
    for k, t in enumerate(lineas):
        f = serif(tams[k], 700, it=(t == "con")); w = dd.textlength(t, font=f)
        dd.text(((W - w) / 2, y), t, font=f, fill=TERRA if t != "con" else ((190, 120, 130) if TEMA == "rosa" else (150, 110, 50))); y += int(tams[k] * 1.18)
    dd.line((W // 2 - 170, y + 30, W // 2 + 170, y + 30), fill=ORO, width=5)
    if sub:
        f = sans(56, "Medium"); w = dd.textlength(sub, font=f); dd.text(((W - w) / 2, y + 62), sub, font=f, fill=TX)
    f = serif(76, 650, it=True); t = "Felices Fiestas"; w = dd.textlength(t, font=f); dd.text(((W - w) / 2, 150), t, font=f, fill=TIT_F)
    return base


def burbuja(im, lado, t, y):
    d = ImageDraw.Draw(im); f = sans(78, "Medium"); w = d.textlength(t, font=f)
    if w > W - 300: f = sans(int(78 * (W - 300) / w), "Medium"); w = d.textlength(t, font=f)
    x0 = 90 if lado == "izq" else W - 90 - w - 80
    fondo, color = ((255, 255, 255), TX) if lado == "izq" else (MOSTAZA, TX)
    d.rounded_rectangle((x0, y, x0 + w + 80, y + 155), 55, fill=fondo, outline=(224, 186, 104), width=3)
    d.text((x0 + 40, y + 34), t, font=f, fill=color)


def cuadros(clave):
    for paso in SERIE[clave]:
        if paso[0] in ("fiesta_txt", "fiesta_big"):
            _, lineas, sub, dur = paso; base = texto_fiesta(lineas, sub, paso[0] == "fiesta_big"); n = int(dur * FPS)
            for i in range(n):
                z = 1 + 0.03 * i / n; ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
                yield base.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
            continue
        if paso[0] == "fiesta":
            _, foto, label, dur = paso; base = tarjeta_fiesta(foto, label); n = int(dur * FPS)
            for i in range(n):
                z = 1 + 0.04 * i / n; ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
                yield base.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
            continue
        if paso[0] == "tarjeta":
            _, lineas, dur = paso; base = fondo_club()[0]; n = int(dur * FPS); logo_club(base, W // 2, 560, 230)
            y0 = 820 if len(lineas) < 4 else (760 if len(lineas) == 4 else (700 if len(lineas) == 5 else 705))
            for i in range(n):
                im = base.copy(); dr = ImageDraw.Draw(im)
                for k, t in enumerate(lineas):
                    if i >= k * 0.35 * FPS:
                        f = serif(120 if len(lineas) < 3 else 104, 700, it=(len(lineas) < 3 and k == 1)); w = dr.textlength(t, font=f)
                        dr.text(((W - w) / 2, y0 + k * 150), t, font=f, fill=TERRA)
                yield im
            continue
        if paso[0] in ("chat", "chat_fiesta"):
            _, msgs, dur = paso; n = int(dur * FPS); base = fondo_club()[0] if paso[0] == "chat" else fondo_fiesta().copy()
            for i in range(n):
                im = base.copy()
                for k, (lado, t) in enumerate(msgs):
                    if i >= k * n / (len(msgs) + 0.6): burbuja(im, lado, t, 640 + k * 220)
                yield im
        else:
            _, foto, textos, dur = paso; n = int(dur * FPS); ph = tenir(cargar(F(foto), W, H), 0.3)
            for i in range(n):
                z = 1 + 0.06 * i / n; ox, oy = int(W * (z - 1) / 2), int(H * (z - 1) / 2)
                im = ph.resize((int(W * z), int(H * z))).crop((ox, oy, ox + W, oy + H))
                for k, (t, y, s, it) in enumerate(textos):
                    if k == 0 or i > 0.35 * FPS: texto(im, t, y, serif(s, 650, it=it), TERRA)
                yield im
    if clave in ("menu", "mesa", "pasos", "el25", "quientrae", "sorteo", "sorteopaz"): return
    c = cierre()
    for i in range(int(2.2 * FPS)): yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


MARCA = os.environ.get("LP_MARCA", "")
if MARCA == "paz":
    TERRA = (28, 45, 110)  # azul del logo Paz Club

    _LOGO_PAZ = Image.open(os.path.join(B, "herramientas", "logo_paz_club.png")).convert("RGBA")

    def logo_club(L, cx, cy, d=300):
        """Logo Paz Club (el del perfil de Instagram @pastaspaz), recortado en círculo."""
        lg = _LOGO_PAZ.resize((d, d), Image.LANCZOS)
        m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((2, 2, d - 3, d - 3), fill=255)
        L.paste(lg, (cx - d // 2, cy - d // 2), m)

    def _paz(x):
        if isinstance(x, str):
            return (x.replace("La Presumida · Florida · Beccar", "Pastas Paz · Olivos").replace("Florida · Beccar", "Olivos · Gutiérrez 1186")
                     .replace("Fiestas en La Presumida", "Fiestas en Pastas Paz").replace("La Presumida", "Pastas Paz"))
        if isinstance(x, (list, tuple)): return type(x)(_paz(i) for i in x)
        return x
    SERIE = {k: _paz(v) for k, v in SERIE.items()}


def render(clave):
    salida = os.path.join(B, "videos", f"{'paz-' if MARCA == 'paz' else ''}viral-{clave}{'-' + TEMA if TEMA else ''}.mp4"); tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.9", "-i", salida, "-frames:v", "1", "-q:v", "2", salida.replace(".mp4", "-portada.jpg")], check=True)
    print("ok", salida, round(total, 1))


if __name__ == "__main__":
    for c in (sys.argv[1:] or SERIE): render(c)
