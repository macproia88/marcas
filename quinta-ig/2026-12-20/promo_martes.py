"""Promo martes 22/12: hoy 37°, mañana 35°, quinta de día $130.000 (lo pidió Juan el 21/12)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "2026-12-14"))
from PIL import ImageDraw
from promo_locos import fondo, centro, f, sol, AMAR, NAR, BL, NEG
A = os.path.dirname(os.path.abspath(__file__))
def pieza(W, H, out, e):
    im = fondo(W, H, 0.55); d = ImageDraw.Draw(im); y = int(60 * e)
    fo = f(int(44 * e)); t = "MAÑANA MARTES"; w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 34, y, (W + w) / 2 + 34, y + int(76 * e)), radius=40, fill=NAR)
    d.text(((W - w) / 2, y + int(8 * e)), t, font=fo, fill=BL); y += int(100 * e)
    centro(d, W, y, "PROMO", f(int(250 * e)), AMAR); y += int(300 * e)
    for t in ("HOY 37°", "MAÑANA 35°"):
        fo = f(int(76 * e)); w = d.textlength(t, font=fo); r = int(36 * e)
        sol(d, int((W - w) / 2 - r - 10 * e), int(y + 55 * e), r)
        d.text(((W - w) / 2 + r + 6 * e + 3, y + 3), t, font=fo, fill=(0, 0, 0)); d.text(((W - w) / 2 + r + 6 * e, y), t, font=fo, fill=BL); y += int(110 * e)
    y2 = H - int(430 * e)
    d.rounded_rectangle((int(60 * e), y2, W - int(60 * e), y2 + int(250 * e)), radius=int(40 * e), fill=NEG)
    centro(d, W, y2 + int(18 * e), "QUINTA DE DÍA", f(int(42 * e)), BL, False)
    centro(d, W, y2 + int(70 * e), "$130.000", f(int(130 * e)), AMAR, False)
    fo = f(int(64 * e)); t = "¡VENÍ YA!"; w = d.textlength(t, font=fo); y3 = H - int(150 * e)
    d.rounded_rectangle(((W - w) / 2 - 50, y3, (W + w) / 2 + 50, y3 + int(110 * e)), radius=55, fill=NAR)
    d.text(((W - w) / 2, y3 + int(14 * e)), t, font=fo, fill=BL)
    im.save(os.path.join(A, out), quality=92)
pieza(1080, 1920, "promo-martes-historia.jpg", 1.0)
pieza(1080, 1350, "promo-martes-post.jpg", 0.72)
