"""Historias del sorteo de El Carpintero 3 (mesa plegable + 2 bancos, sorteo martes 30/12)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import viral as v, piezas_v2 as pv
OUT = os.path.join(pv.BASE, "img", "sorteo"); os.makedirs(OUT, exist_ok=True)
PREMIO = Image.open(os.path.join(pv.BASE, "catalogo", "p", "1eda63d55ad1.jpg")).convert("RGB")


def hist(t1, t2, t3, nombre, con_foto=True):
    L = pv.fondo_estudio(1080, 1920, piso=0.999).convert("RGB"); d = ImageDraw.Draw(L)
    def fit(t, n):
        while d.textlength(t, font=v.f("InterDisplay-Black.otf", n)) > 920: n -= 4
        return v.f("InterDisplay-Black.otf", n)
    d.text((80, 220), t1, font=fit(t1, 120), fill=v.TX)
    d.text((80, 360), t2, font=fit(t2, 130), fill=v.TERRA)
    y = 560
    if con_foto:
        pw = 920; foto = PREMIO.resize((pw, int(pw * PREMIO.height / PREMIO.width)), Image.LANCZOS)
        foto = foto.crop((0, int(foto.height * 0.12), pw, int(foto.height * 0.88)))
        L.paste(foto, (80, y)); y += foto.height + 40
    for k, l in enumerate(t3):
        d.text((80, y + k * 72), l, font=v.f("Inter-SemiBold.otf", 50), fill=v.TX)
    d.text((80, 1540), "Sorteo martes 30/12 · @elcarpintero3f", font=v.f("Inter-Bold.otf", 46), fill=v.TERRA)
    pv.sello(pv.firma(L)).save(os.path.join(OUT, nombre), quality=92)


hist("¡SORTEO!", "MESA + 2 BANCOS", ["Mesa plegable de 2 m de pino macizo,", "valuada en $139.900.", "Entrá al reel y participá."], "h-sorteo-anuncio.jpg")
hist("¿YA ESTÁS", "PARTICIPANDO?", ["Seguinos, dale me gusta al reel", "y etiquetá a 2 amigos."], "h-sorteo-recordatorio.jpg")
hist("ÚLTIMOS DÍAS", "PARA PARTICIPAR", ["El martes 30/12 sorteamos", "la mesa plegable + 2 bancos."], "h-sorteo-ultimos.jpg")
hist("HOY", "SORTEAMOS", ["Esta noche anunciamos", "al ganador en historias."], "h-sorteo-hoy.jpg", con_foto=False)
print("ok")
