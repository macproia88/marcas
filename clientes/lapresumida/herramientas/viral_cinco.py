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
 "navidad": [("tarjeta", ["Ya podés encargar", "tu mesa de Navidad"], 2.4),
             ("foto", "../full/DVJPy50iG09", [("Matambre relleno", 1500, 110, True)], 1.8),
             ("foto", "../fiestas/matambre", [("Matambre", 1500, 120, True)], 2.0),
             ("foto", "../fiestas/vitel-tone", [("Vitel toné", 1500, 120, True)], 2.0),
             ("foto", "../fiestas/arrollado", [("Arrollado", 1500, 120, True)], 1.8),
             ("foto", "../fiestas/arrollado-atun", [("Arrollado de atún", 1500, 110, True)], 1.8),
             ("tarjeta", ["Matambre", "Vitel toné", "Lengua", "Ensalada rusa", "Arrollado"], 3.0),
             ("foto", "plato-ravioles-tuco-3", [("Y las pastas\npara el 24 y el 25", 760, 104, True)], 2.0),
             ("foto", "raviolones-tres-masas", [("Encargá con tiempo", 800, 110, False), ("En el local o por WhatsApp", 1000, 74, True)], 2.4)],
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


def burbuja(im, lado, t, y):
    d = ImageDraw.Draw(im); f = sans(78, "Medium"); w = d.textlength(t, font=f)
    x0 = 90 if lado == "izq" else W - 90 - w - 80
    fondo, color = ((255, 255, 255), TX) if lado == "izq" else (MOSTAZA, TX)
    d.rounded_rectangle((x0, y, x0 + w + 80, y + 155), 55, fill=fondo, outline=(224, 186, 104), width=3)
    d.text((x0 + 40, y + 34), t, font=f, fill=color)


def cuadros(clave):
    for paso in SERIE[clave]:
        if paso[0] == "tarjeta":
            _, lineas, dur = paso; base = fondo_club()[0]; n = int(dur * FPS); logo_club(base, W // 2, 560, 230)
            y0 = 820 if len(lineas) < 4 else (760 if len(lineas) == 4 else 700)
            for i in range(n):
                im = base.copy(); dr = ImageDraw.Draw(im)
                for k, t in enumerate(lineas):
                    if i >= k * 0.35 * FPS:
                        f = serif(120 if len(lineas) < 3 else 104, 700, it=(len(lineas) < 3 and k == 1)); w = dr.textlength(t, font=f)
                        dr.text(((W - w) / 2, y0 + k * 150), t, font=f, fill=TERRA)
                yield im
            continue
        if paso[0] == "chat":
            _, msgs, dur = paso; n = int(dur * FPS); base = fondo_club()[0]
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
    c = cierre()
    for i in range(int(2.2 * FPS)): yield Image.blend(Image.new("RGB", (W, H), CREMA), c, min(1, i / 8))


def render(clave):
    salida = os.path.join(B, "videos", f"viral-{clave}.mp4"); tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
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
