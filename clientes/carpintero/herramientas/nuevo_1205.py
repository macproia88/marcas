"""Nuevo ingreso 05/12: sillones de paraíso lustrado (material de Shuli)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import piezas_v2 as pv, reels_wa1127 as r
r.W = os.path.join(pv.BASE, "fotos", "wa-1205")
TX = (31, 27, 22); MU = (122, 113, 104); VERDE = (47, 125, 79)

r.armar("1205-reel-sillones-paraiso.mp4", [
    ("v1.mp4", 0.0, 6.0, "NUEVO INGRESO", "Sillón de paraíso lustrado"),
    ("v1.mp4", 6.0, 5.6, "Almohadones incluidos", "Asiento de 12 cm · muy cómodo"),
], ("$225.000 cada uno\nJuego x2 $399.000", ["Efectivo o transferencia"] + r.DIR), "acustico")

out = os.path.join(pv.BASE, "img", "viral"); arch = []
rel = pv.a_estudio("wa-1205/f2.jpg", "sillones-paraiso.jpg", alto=0.6)
L = Image.open(os.path.join(pv.F, rel)).convert("RGB"); d = ImageDraw.Draw(L)
d.text((540, 80), "NUEVO INGRESO", font=r.f("InterDisplay-Black.otf", 84), fill=r.TERRA, anchor="ma")
d.text((540, 185), "Sillones de paraíso lustrado", font=r.f("Inter-SemiBold.otf", 44), fill=TX, anchor="ma")
p = os.path.join(out, "1205-sillones-0.jpg"); pv.sello(pv.firma(L)).save(p, quality=93); arch.append(p)
# medidas
L = pv.fondo_estudio(1080, 1350, piso=0.999).convert("RGB"); d = ImageDraw.Draw(L)
d.text((540, 110), "MEDIDAS", font=r.f("InterDisplay-Black.otf", 84), fill=r.TERRA, anchor="ma")
filas = [("Alto", "62 cm"), ("Profundidad", "67 cm"), ("Ancho", "81 cm"), ("Altura del asiento", "40 cm"),
         ("Almohadón de asiento", "12 cm"), ("Almohadón respaldo", "35 x 35 cm"), ("Madera", "Paraíso lustrado")]
y = 280
for a, b in filas:
    d.text((140, y), a, font=r.f("Inter-Medium.otf", 44), fill=MU); d.text((940, y), b, font=r.f("Inter-SemiBold.otf", 46), fill=TX, anchor="ra")
    d.line((140, y + 70, 940, y + 70), fill=(220, 210, 196), width=2); y += 105
p = os.path.join(out, "1205-sillones-1.jpg"); pv.sello(pv.firma(L)).save(p, quality=93); arch.append(p)
# precio
L = pv.fondo_estudio(1080, 1350, piso=0.999).convert("RGB"); d = ImageDraw.Draw(L)
d.text((540, 150), "PRECIO DE FÁBRICA", font=r.f("InterDisplay-Black.otf", 70), fill=TX, anchor="ma")
d.text((540, 330), "Cada sillón", font=r.f("Inter-Medium.otf", 50), fill=MU, anchor="ma")
d.text((540, 400), "$225.000", font=r.f("InterDisplay-Black.otf", 150), fill=r.TERRA, anchor="ma")
d.text((540, 640), "Juego x2", font=r.f("Inter-Medium.otf", 50), fill=MU, anchor="ma")
d.text((540, 710), "$399.000", font=r.f("InterDisplay-Black.otf", 150), fill=VERDE, anchor="ma")
d.rounded_rectangle((290, 920, 790, 1000), 40, fill=VERDE)
d.text((540, 960), "Efectivo o transferencia", font=r.f("Inter-Bold.otf", 36), fill="white", anchor="mm")
p = os.path.join(out, "1205-sillones-2.jpg"); pv.sello(pv.firma(L)).save(p, quality=93); arch.append(p)
print(arch)
