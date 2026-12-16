"""Cartel A1 (594x841 mm, 150 dpi) del sorteo navideño para imprimir. Mismo diseño que la historia."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import viral_cinco as v
PAZ = v.MARCA == "paz"
LOCAL = os.environ.get("SORTEO_LOCAL", "")  # florida | beccar | vacío = los dos
HORA = {"florida": "11 h", "beccar": "9 h"}
if PAZ: logo_club = v.logo_club
else: from reel_club import logo_club

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PX_W, PX_H, DPI = 3508, 4967, 150          # A1 a 150 dpi
S = PX_W / 1080; UH = PX_H / S              # diseño en "unidades" de 1080 de ancho
ORO, BORDO, TX = v.ORO_F, ((210, 50, 45) if PAZ else (128, 30, 40)), v.TX
def u(x): return int(round(x * S))

base = v.fondo_fiesta()
cy0 = (v.H - int(UH)) // 2
fondo = base.crop((0, cy0, v.W, cy0 + int(UH))).resize((PX_W, PX_H), Image.LANCZOS)
d = ImageDraw.Draw(fondo)
def c(t, y, f, col):
    w = d.textlength(t, font=f); d.text(((PX_W - w) / 2, u(y)), t, font=f, fill=col)

c("Felices Fiestas", 35, v.serif(u(80), 650, it=True), v.TIT_F)
logo_club(fondo, PX_W // 2, u(245), u(210))
items = [("Gran sorteo navideño", v.serif(u(62), 650, it=True), v.TERRA, 100),
         ("Jueves 24 de diciembre", v.serif(u(76), 650), v.TERRA, 108),
         ("-", None, None, 38),
         *([("Pastas Paz", v.serif(u(96), 700), BORDO, 125), ("a las 13 h", v.serif(u(140), 700), BORDO, 145)] if PAZ else
           ([("La Presumida " + LOCAL.capitalize(), v.serif(u(86), 700), BORDO, 125), ("a las " + HORA[LOCAL], v.serif(u(140), 700), BORDO, 145)] if LOCAL else
           [("Beccar · 9 h", v.serif(u(118), 700), BORDO, 135), ("Florida · 11 h", v.serif(u(118), 700), BORDO, 135)])),
         ("-", None, None, 38),
         ("Se sortean", v.sans(u(56), "Medium"), TX, 74),
         ("3 cajas navideñas", v.serif(u(92), 700), v.TERRA, 120),
         ("¡y muchos premios más!", v.serif(u(60), 600, it=True), (150, 110, 50), 96),
         ("pill", None, None, 96)]
top = 375; bot = top + sum(i[3] for i in items) + 125
d.rounded_rectangle((u(70), u(top), PX_W - u(70), u(bot)), u(56), fill=v.CARTA_F, outline=ORO, width=u(10))
d.rounded_rectangle((u(96), u(top + 26), PX_W - u(96), u(bot - 26)), u(42), outline=ORO, width=u(3))
y = top + 68
for t, f, col, h in items:
    if t == "-": d.line((PX_W // 2 - u(170), u(y + 10), PX_W // 2 + u(170), u(y + 10)), fill=ORO, width=u(5))
    elif t == "pill":
        pill = "Hay que estar presente"; f = v.sans(u(54), "Medium"); w = d.textlength(pill, font=f)
        d.rounded_rectangle(((PX_W - w) / 2 - u(50), u(y), (PX_W + w) / 2 + u(50), u(y + 96)), u(48), fill=ORO)
        d.text(((PX_W - w) / 2, u(y + 18)), pill, font=f, fill=(255, 250, 240))
    else: c(t, y, f, col)
    y += h
c("Gutiérrez 1186, Olivos · Comprá, dejá tus datos y participá" if PAZ else "Comprá en el local, dejá tus datos y participá", bot + 22, v.sans(u(38), "Medium"), (255, 240, 220))
print("unidades alto", round(UH), "bot", bot)
fondo = fondo.convert("RGB")
out = os.path.join(B, "img", ("paz-" if PAZ else "") + "sorteo-cartel-A1" + ("-" + LOCAL if LOCAL else ""))
fondo.save(out + ".pdf", resolution=DPI); fondo.save(out + ".jpg", quality=92, dpi=(DPI, DPI))
fondo.resize((540, int(540 * PX_H / PX_W))).save("/tmp/a1_prev.jpg", quality=85)
print(out)
