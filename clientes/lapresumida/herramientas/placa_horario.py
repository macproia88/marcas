"""Placa de fiestas con el horario del 24 y 31 (historia 1080x1920 y feed 1080x1350)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import viral_cinco as v

ORO, BORDO, TX = v.ORO_F, ((120, 38, 80) if v.TEMA == "rosa" else ((210, 50, 45) if v.MARCA == "paz" else (128, 30, 40))), v.TX
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def placa(alto):
    fondo = v.fondo_fiesta().copy()
    if alto != v.H:
        fondo = fondo.crop((0, (v.H - alto) // 2, v.W, (v.H - alto) // 2 + alto))
    d = ImageDraw.Draw(fondo); W = v.W
    k = alto / 1920
    def c(t, y, f, col):
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)
    y0 = 40 if alto < 1900 else 130
    c("Felices Fiestas", y0, v.serif(80, 650, it=True), v.TIT_F)
    ly = y0 + (210 if alto < 1900 else 340)
    v.logo_club(fondo, W // 2, ly, 200 if alto < 1900 else 270)
    chico = alto < 1900
    items = [("Horario de fiestas", v.serif(64 if chico else 70, 600, it=True), ((176, 110, 120) if v.TEMA == "rosa" else (150, 110, 50)), 100 if chico else 120),
             ("24 y 31", v.serif(150 if chico else 170, 700), v.TERRA, 170 if chico else 200),
             ("de diciembre", v.serif(72 if chico else 80, 600), v.TERRA, 110 if chico else 125),
             ("-", None, None, 40 if chico else 45),
             ("Abrimos de", v.sans(56 if chico else 60, "Medium"), TX, 80 if chico else 90),
             ("9 a 15:30", v.serif(150 if chico else 175, 700), BORDO, 205 if chico else 235),
             ("pill", None, None, 96)]
    if not chico: items.insert(0, ("Hacé tu pedido con anticipación", v.serif(54, 600, it=True), v.TERRA, 110))
    alto_c = sum(it[3] for it in items) + (110 if chico else 140)
    top = ly + (140 if chico else 190); bot = top + alto_c
    d.rounded_rectangle((70, top, W - 70, bot), 56, fill=v.CARTA_F, outline=ORO, width=10)
    d.rounded_rectangle((96, top + 26, W - 96, bot - 26), 42, outline=ORO, width=3)
    cy = top + (55 if chico else 70)
    for t, f, col, h in items:
        if t == "-": d.line((W // 2 - 170, cy, W // 2 + 170, cy), fill=ORO, width=5)
        elif t == "pill":
            pill = "Olivos · Gutiérrez 1186" if v.MARCA == "paz" else "Florida · Beccar"; f = v.sans(54, "Medium"); w = d.textlength(pill, font=f)
            d.rounded_rectangle(((W - w) / 2 - 50, cy, (W + w) / 2 + 50, cy + 96), 48, fill=ORO)
            d.text(((W - w) / 2, cy + 18), pill, font=f, fill=(255, 250, 240))
        else: c(t, cy, f, col)
        cy += h
    return fondo.convert("RGB")

os.makedirs(os.path.join(B, "img"), exist_ok=True)
for nom, alto in (("horario-fiestas-historia", 1920), ("horario-fiestas-feed", 1350)):
    p = os.path.join(B, "img", ("paz-" if v.MARCA == "paz" else "") + nom + ("-" + v.TEMA if v.TEMA else "") + ".jpg"); placa(alto).save(p, quality=93); print(p)
