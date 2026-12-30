"""Nuevo ingreso 30/12: juego de mesa ratona + 4 puff tapizados (material de Shuli; precio $119.000 según Juan)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import piezas_v2 as pv, reels_wa1127 as r
r.W = os.path.join(pv.BASE, "fotos", "wa-1230")
TX = (31, 27, 22); MU = (122, 113, 104); VERDE = (47, 125, 79)

r.armar("1230-reel-puff-ratona.mp4", [
    ("v2.mp4", 0.3, 5.5, "NUEVO INGRESO", "Mesa ratona + 4 puff tapizados"),
    ("v1.mp4", 1.0, 5.5, "MADERA MACIZA", "Puff con estante abajo"),
], ("Juego completo\n$119.000", ["Efectivo o transferencia"] + r.DIR), "alegre")

out = os.path.join(pv.BASE, "img", "viral")
for k, src in enumerate(["f9.jpg", "f12.jpg"]):
    rel = pv.a_estudio("wa-1230/" + src, f"puff-ratona-{k}.jpg", alto=0.62)
    L = Image.open(os.path.join(pv.F, rel)).convert("RGB"); d = ImageDraw.Draw(L)
    if k == 0:
        d.text((540, 80), "NUEVO INGRESO", font=r.f("InterDisplay-Black.otf", 84), fill=r.TERRA, anchor="ma")
        d.text((540, 185), "Mesa ratona + 4 puff tapizados", font=r.f("Inter-SemiBold.otf", 44), fill=TX, anchor="ma")
    else:
        d.text((540, 80), "JUEGO COMPLETO", font=r.f("InterDisplay-Black.otf", 80), fill=TX, anchor="ma")
        d.text((540, 180), "$119.000", font=r.f("InterDisplay-Black.otf", 110), fill=r.TERRA, anchor="ma")
    pv.sello(pv.firma(L)).save(os.path.join(out, f"1230-puff-{k}.jpg"), quality=93)
print("ok")
