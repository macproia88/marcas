"""Historia de Pastas Paz: sorteo navideño + horario de cierre 24 y 31 (mismo formato que las placas de fiestas)."""
import os, sys
os.environ["LP_MARCA"] = "paz"
sys.path.insert(0, os.path.dirname(__file__))
from PIL import ImageDraw
import viral_cinco as v
ORO, ROJO, TX = v.ORO_F, (210, 50, 45), v.TX
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fondo = v.fondo_fiesta().copy(); d = ImageDraw.Draw(fondo); W = v.W
def c(t, y, f, col):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)
c("Felices Fiestas", 110, v.serif(80, 650, it=True), v.TIT_F)
ly = 400; v.logo_club(fondo, W // 2, ly, 250)
items = [("Gran sorteo navideño", v.serif(60, 650, it=True), v.TERRA, 100),
         ("Jueves 24 de diciembre", v.serif(72, 600), v.TERRA, 105),
         ("a las 13 h", v.serif(140, 700), ROJO, 170),
         ("Se sortean 3 cajas navideñas", v.serif(56, 650), v.TERRA, 80),
         ("¡y muchos premios más!", v.serif(52, 600, it=True), (150, 110, 50), 80),
         ("-", None, None, 45),
         ("Horario 24 y 31", v.sans(58, "Medium"), TX, 85),
         ("de 9 a 15:30", v.serif(130, 700), ROJO, 160),
         ("pill", None, None, 96)]
top = ly + 170; bot = top + sum(i[3] for i in items) + 130
d.rounded_rectangle((70, top, W - 70, bot), 56, fill=v.CARTA_F, outline=ORO, width=10)
d.rounded_rectangle((96, top + 26, W - 96, bot - 26), 42, outline=ORO, width=3)
y = top + 65
for t, f, col, h in items:
    if t == "-": d.line((W // 2 - 170, y + 10, W // 2 + 170, y + 10), fill=ORO, width=5)
    elif t == "pill":
        p = "Olivos · Gutiérrez 1186"; f = v.sans(52, "Medium"); w = d.textlength(p, font=f)
        d.rounded_rectangle(((W - w) / 2 - 50, y, (W + w) / 2 + 50, y + 96), 48, fill=ORO)
        d.text(((W - w) / 2, y + 18), p, font=f, fill=(255, 250, 240))
    else: c(t, y, f, col)
    y += h
c("Comprá, dejá tus datos y vení al sorteo", bot + 25, v.sans(40, "Medium"), (255, 240, 220))
c("Hacé tu pedido con anticipación", bot + 80, v.sans(40, "Medium"), (255, 240, 220))
out = os.path.abspath(os.path.join(B, "..", "pastaspaz", "img")); os.makedirs(out, exist_ok=True)
p = os.path.join(out, "sorteo-y-horario-historia.jpg"); fondo.convert("RGB").save(p, quality=93); print(p, bot)
