"""Slide 1920x1080: Instagram La Presumida y Pastas Paz, antes y ahora (paleta roja de la reunión)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from semana import sans
from PIL import Image, ImageDraw
W, H = 1920, 1080
ROJO, ROJO2, CREMA, TX, GRIS, VERDE = (163, 28, 38), (120, 18, 26), (250, 244, 236), (40, 30, 28), (130, 118, 110), (30, 130, 70)
im = Image.new("RGB", (W, H), CREMA); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 150), fill=ROJO)
d.text((60, 28), "Instagram: antes y ahora", font=sans(64, "Bold"), fill="white")
d.text((60, 102), "Desde que empezamos a publicar con el robot (11/12) · actualizado 22/12/2026 07:30", font=sans(28, "Medium"), fill=(255, 215, 215))

def bloque(x0, titulo, sub, antes, ahora, nota):
    w = 880
    d.rounded_rectangle((x0, 185, x0 + w, 1040), 30, fill="white", outline=(230, 215, 205), width=2)
    d.text((x0 + 40, 210), titulo, font=sans(48, "Bold"), fill=ROJO)
    d.text((x0 + 40, 272), sub, font=sans(26, "Medium"), fill=GRIS)
    cw = (w - 100) // 2
    for i, (lab, filas, col) in enumerate((("ANTES", antes, GRIS), ("AHORA", ahora, VERDE))):
        cx = x0 + 40 + i * (cw + 20)
        d.rounded_rectangle((cx, 325, cx + cw, 345 + 58), 14, fill=col)
        d.text((cx + cw // 2, 364), lab, font=sans(32, "Bold"), fill="white", anchor="mm")
        y = 430
        for big, small in filas:
            d.text((cx + 10, y), big, font=sans(58 if len(big) < 9 else 44, "Bold"), fill=TX if i == 0 else ROJO2)
            yy = y + 66
            for ln in small.split("\n"):
                d.text((cx + 10, yy), ln, font=sans(25, "Medium"), fill=GRIS); yy += 32
            y += 165
    d.rounded_rectangle((x0 + 30, 935, x0 + w - 30, 1020), 18, fill=(253, 236, 236))
    yy = 948
    for ln in nota.split("\n"):
        d.text((x0 + 50, yy), ln, font=sans(27, "SemiBold"), fill=ROJO2); yy += 34

bloque(60, "La Presumida", "@lapresumidapastas · 8.835 seguidores",
       [("34 días", "sin publicar"), ("23", "personas alcanzadas\npor día"), ("0,6", "interacciones por día\nnadie compartía")],
       [("14", "publicaciones en 10 días\n(7 reels + 7 historias)"), ("120", "personas por día\n(5 veces más)"), ("16,5", "interacciones por día (27 veces\nmás) · 61 compartidos")],
       "El mejor: reel del Club · 467 vistas · 58 compartidos\nLlega a Beccar y Florida: los barrios de los locales")
bloque(980, "Pastas Paz", "@pastaspaz · 18,7 mil seguidores · todavía sin robot",
       [("Julio", "última publicación\n(fotos de diseño)"), ("771", "vistas del último\nreel que se subió"), ("—", "casi sin reels\nen la cuenta")],
       [("5", "publicaciones en 4 días\n(4 reels + placa sorteo)"), ("1.121", "vistas en los reels\nnuevos (y sumando)"), ("674", "vistas del duelo de\npasteros en 17 horas")],
       "Lo que más rinde: video con la gente real del local\nCon el robot vamos a medir igual que La Presumida")
im.save(os.path.join(os.path.dirname(os.path.dirname(__file__)), "img", "antes-ahora-dos-cuentas.png")); print("ok")
