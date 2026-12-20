"""Historia 'Somos 15 mil' (20/12/2026, pedido de Juan)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "2026-12-14"))
from PIL import ImageDraw
from promo_locos import fondo, centro, f, AMAR, NAR, BL, NEG
A = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
im = fondo(W, H, 0.55); d = ImageDraw.Draw(im)
fo = f(48); t = "¡GRACIAS!"; w = d.textlength(t, font=fo)
d.rounded_rectangle(((W - w) / 2 - 40, 110, (W + w) / 2 + 40, 195), radius=42, fill=NAR); d.text(((W - w) / 2, 118), t, font=fo, fill=BL)
centro(d, W, 230, "SOMOS", f(110), BL)
centro(d, W, 360, "15 MIL", f(230), AMAR)
y2 = H - 560
d.rounded_rectangle((70, y2, W - 70, y2 + 300), radius=40, fill=NEG)
centro(d, W, y2 + 30, "A los 20K sorteamos", f(52), BL, False)
centro(d, W, y2 + 105, "2 NOCHES GRATIS", f(84), AMAR, False)
centro(d, W, y2 + 215, "en la casa con pileta", f(46, "Regular"), BL, False)
fo = f(46); t = "Compartí y etiquetá a tus amigos"; w = d.textlength(t, font=fo)
d.rounded_rectangle(((W - w) / 2 - 40, H - 200, (W + w) / 2 + 40, H - 110), radius=45, fill=NAR); d.text(((W - w) / 2, H - 190), t, font=fo, fill=BL)
im.save(os.path.join(A, "somos-15mil-historia.jpg"), quality=92)
