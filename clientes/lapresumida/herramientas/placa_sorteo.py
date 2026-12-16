"""Placa historia del sorteo navideño, mismo formato que la del horario (una por local)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import ImageDraw
import viral_cinco as v

ORO, BORDO, TX = v.ORO_F, (128, 30, 40), v.TX
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALES = {"florida": ("Florida", "11 h"), "beccar": ("Beccar", "9 h")}

def placa(local, hora):
    fondo = v.fondo_fiesta().copy(); d = ImageDraw.Draw(fondo); W = v.W
    def c(t, y, f, col):
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)
    c("Felices Fiestas", 130, v.serif(80, 650, it=True), v.TIT_F)
    ly = 470; v.logo_club(fondo, W // 2, ly, 270)
    items = [("Gran sorteo navideño", v.serif(60, 650, it=True), v.TERRA, 105),
             ("Jueves 24 de diciembre", v.serif(74, 600), v.TERRA, 108),
             ("a las " + hora, v.serif(165, 700), BORDO, 200),
             ("-", None, None, 45),
             ("Se sortean", v.sans(56, "Medium"), TX, 82),
             ("3 canastas", v.serif(140, 700), v.TERRA, 165),
             ("navideñas", v.serif(84, 650), v.TERRA, 112),
             ("¡y muchos premios más!", v.serif(58, 600, it=True), (150, 110, 50), 100),
             ("pill", None, None, 96)]
    top = ly + 190; bot = top + sum(i[3] for i in items) + 140
    d.rounded_rectangle((70, top, W - 70, bot), 56, fill=v.CARTA_F, outline=ORO, width=10)
    d.rounded_rectangle((96, top + 26, W - 96, bot - 26), 42, outline=ORO, width=3)
    cy = top + 70
    for t, f, col, h in items:
        if t == "-": d.line((W // 2 - 170, cy, W // 2 + 170, cy), fill=ORO, width=5)
        elif t == "pill":
            pill = "Sorteo en " + local; f = v.sans(54, "Medium"); w = d.textlength(pill, font=f)
            d.rounded_rectangle(((W - w) / 2 - 50, cy, (W + w) / 2 + 50, cy + 96), 48, fill=ORO)
            d.text(((W - w) / 2, cy + 18), pill, font=f, fill=(255, 250, 240))
        else: c(t, cy, f, col)
        cy += h
    c("Comprá en el local, dejá tus datos y vení al sorteo", bot + 28, v.sans(38, "Medium"), (255, 240, 220))
    return fondo.convert("RGB")

for k, (local, hora) in LOCALES.items():
    p = os.path.join(B, "img", f"sorteo-historia-{k}.jpg"); placa(local, hora).save(p, quality=93); print(p)
