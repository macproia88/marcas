"""Promo lunes 21/12: 34° de térmica, quinta de día desde $130.000 (lo pidió Juan). Historia 9:16 y post 4:5."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "2026-12-14"))
from PIL import ImageDraw
from promo_locos import fondo, centro, f, sol, AMAR, NAR, BL, NEG
A = os.path.dirname(os.path.abspath(__file__))
def pieza(W, H, out, cy, e):
    im = fondo(W, H, cy); d = ImageDraw.Draw(im); y = int(60 * e)
    fo = f(int(44 * e)); t = "MAÑANA LUNES"; w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 34, y, (W + w) / 2 + 34, y + int(76 * e)), radius=40, fill=NAR)
    d.text(((W - w) / 2, y + int(8 * e)), t, font=fo, fill=BL); y += int(100 * e)
    centro(d, W, y, "PROMO", f(int(250 * e)), AMAR); y += int(300 * e)
    fo = f(int(78 * e)); w = d.textlength("34° de térmica", font=fo); r = int(40 * e)
    sol(d, int((W - w) / 2 - r - 10 * e), int(y + 58 * e), r)
    d.text(((W - w) / 2 + r + 6 * e + 3, y + 3), "34° de térmica", font=fo, fill=(0, 0, 0)); d.text(((W - w) / 2 + r + 6 * e, y), "34° de térmica", font=fo, fill=BL); y += int(125 * e)
    centro(d, W, y, "Pileta, sol y relax 💦" .replace(" 💦", ""), f(int(46 * e), "Regular"), BL)
    y2 = H - int(430 * e)
    d.rounded_rectangle((int(60 * e), y2, W - int(60 * e), y2 + int(250 * e)), radius=int(40 * e), fill=(0, 0, 0, 0) if False else NEG)
    centro(d, W, y2 + int(18 * e), "QUINTA DE DÍA DESDE", f(int(42 * e)), BL, False)
    centro(d, W, y2 + int(70 * e), "$130.000", f(int(130 * e)), AMAR, False)
    fo = f(int(64 * e)); t = "¡HABLAME YA!"; w = d.textlength(t, font=fo); y3 = H - int(150 * e)
    d.rounded_rectangle(((W - w) / 2 - 50, y3, (W + w) / 2 + 50, y3 + int(110 * e)), radius=55, fill=NAR)
    d.text(((W - w) / 2, y3 + int(14 * e)), t, font=fo, fill=BL)
    im.save(os.path.join(A, out), quality=92)
pieza(1080, 1920, "promo-lunes-historia.jpg", 0.55, 1.0)
pieza(1080, 1350, "promo-lunes-post.jpg", 0.55, 0.72)
