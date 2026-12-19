"""Historia 9:16 'Lunes 21 libre - PROMO - hablame' (sin precio, Poppins)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "2026-12-14"))
from PIL import ImageDraw
from promo_locos import fondo, centro, f, AMAR, NAR, BL
W, H = 1080, 1920
im = fondo(W, H, 0.56); d = ImageDraw.Draw(im)
def pastilla(y, t, size, pad=40, alto=None):
    fo = f(size); w = d.textlength(t, font=fo); alto = alto or int(size * 1.7)
    d.rounded_rectangle(((W - w) / 2 - pad, y, (W + w) / 2 + pad, y + alto), radius=alto // 2, fill=NAR)
    d.text(((W - w) / 2, y + (alto - size * 1.25) / 2), t, font=fo, fill=BL)
pastilla(90, "ESTE LUNES", 46)
centro(d, W, 210, "LUNES 21", f(130), BL)
centro(d, W, 370, "LIBRE", f(190), AMAR)
y = 1180
centro(d, W, y, "Casa con pileta o quinta", f(50, "Regular"), BL); y += 70
centro(d, W, y, "para pasar el día", f(50, "Regular"), BL); y += 100
centro(d, W, y, "PROMOOO", f(185), AMAR); y += 250
centro(d, W, y, "General Rodríguez", f(42, "Regular"), BL); y += 90
pastilla(y, "¡HABLAME!", 66, pad=60, alto=115); y += 150
centro(d, W, y, "@quintaelflorido", f(38, "Regular"), BL)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lunes-libre-historia.jpg"), quality=92)
