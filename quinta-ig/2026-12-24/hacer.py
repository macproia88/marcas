"""Nochebuena 24/12: 4 publicaciones de feed (formato que funcionó: fotos reales + cartelito simple) y 8 historias. Sin precios."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A)
FU = os.path.join(B, "alertas", "fuentes"); FL = os.path.join(B, "fotos-limpias"); PR = os.path.join(B, "2026-12-23", "premium")
CA = os.path.join(B, "2026-12-15", "casa-adentro")
NEG, ROJO, BL = (0, 0, 0), (196, 22, 28), (255, 255, 255)
def foto(p, W, H, cy=0.55):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, cy))
    return ImageEnhance.Color(im).enhance(1.05)
def cartel(im, lineas, y, caja=NEG, s=40):
    d = ImageDraw.Draw(im); fo = ImageFont.truetype(os.path.join(FU, "Poppins-Bold.ttf"), s); W = im.width
    for t in lineas:
        w = d.textlength(t, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 22, y - 8, (W + w) / 2 + 22, y + s * 1.5), radius=14, fill=caja)
        d.text(((W - w) / 2, y), t, font=fo, fill=BL); y += int(s * 1.75)
    return im
def guardar(im, n): p = os.path.join(A, n); im.save(p, quality=93); return p
P = lambda n: os.path.join(PR, n); L = lambda n: os.path.join(FL, n); K = lambda n: os.path.join(CA, n)
# --- Feed A: lunes 28 despedida de año (carrusel) ---
fa = [P("premium-1.jpg"), L("limpia-10.jpg"), L("limpia-02.jpg"), P("premium-4.jpg"), L("limpia-07.jpg"), L("limpia-05.jpg")]
for i, f in enumerate(fa):
    im = foto(f, 1080, 1350)
    if i == 0: cartel(im, ["Se liberó el lunes 28!!", "Despedida de año con tu grupo", "Hasta 15 personas", "Etiquetá a tu grupo!"], 830)
    guardar(im, f"a{i+1}.jpg")
# --- Feed B: casa 4 al 8 de enero (carrusel) ---
fb = [P("premium-7.jpg"), L("hoy-casa.jpg"), P("premium-5.jpg"), P("premium-6.jpg"), K("cocina-2.jpg"), L("limpia-01.jpg")]
for i, f in enumerate(fb):
    im = foto(f, 1080, 1350)
    if i == 0: cartel(im, ["Se liberó la casa del 4 al 8 de enero!!", "Vacaciones en familia con pileta propia", "Duermen hasta 8", "Háblame!"], 820, s=38)
    guardar(im, f"b{i+1}.jpg")
# --- Feed C: quinta de día enero (carrusel) ---
fc = [P("premium-8.jpg"), P("premium-3.jpg"), L("limpia-06.jpg"), P("premium-2.jpg"), L("hoy-caminito.jpg")]
for i, f in enumerate(fc):
    im = foto(f, 1080, 1350)
    if i == 0: cartel(im, ["Enero en la quinta!!", "Libre para pasar el día del 4 al 10", "Hasta 15 personas", "Etiquetá a tu grupo!"], 830)
    guardar(im, f"c{i+1}.jpg")
# --- Feed D: Feliz Navidad (una foto) ---
im = foto(P("premium-2.jpg"), 1080, 1350); cartel(im, ["Feliz Navidad!!", "Gracias por elegirnos este año", "Quinta El Florido"], 860, caja=ROJO, s=44); guardar(im, "d1.jpg")
# --- Historias ---
H = [("s1", P("premium-1.jpg"), ["Feliz Nochebuena!!", "Que la pasen lindo en familia"], ROJO),
     ("s2", L("limpia-10.jpg"), ["Año Nuevo y enero...", "¿en casa o en una quinta?", "Respondé esta historia!"], NEG),
     ("s3", L("limpia-02.jpg"), ["¿Para qué fecha", "estás buscando quinta?", "Escribinos y te pasamos info"], NEG),
     ("s4", P("premium-7.jpg"), ["Se liberó la casa del 4 al 8 de enero!!", "Pileta propia · duermen hasta 8", "Háblame!"], NEG),
     ("s5", P("premium-4.jpg"), ["Lunes 28 libre!!", "Despedida de año con tu grupo", "Hasta 15 personas"], NEG),
     ("s6", P("premium-8.jpg"), ["Enero: quinta para pasar el día", "Libre del 4 al 10", "Etiquetá a tu grupo!"], NEG),
     ("s7", P("premium-2.jpg"), ["Feliz Navidad!!", "Gracias a los 15.000 que nos siguen", "Quinta El Florido"], ROJO),
     ("s8", L("limpia-09.jpg"), ["¿Ya planeaste enero?", "Casa libre del 4 al 8", "Quinta de día del 4 al 10"], NEG)]
for n, f, t, caja in H:
    im = foto(f, 1080, 1920); cartel(im, t, 1180, caja=caja, s=46); guardar(im, f"{n}.jpg")
