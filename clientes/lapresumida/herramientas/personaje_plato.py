"""Personaje del afiche sosteniendo el plato dibujado -> personaje/presumida-plato.png"""
import os
from PIL import Image, ImageDraw
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ch = Image.open(os.path.join(B, "personaje", "presumida.png")).convert("RGBA"); a = np.array(ch)[..., :3].astype(int)
reg = a[380:470, 300:420].reshape(-1, 3); sk = reg[(reg[:, 0] > 200) & (reg[:, 1] > 130) & (reg[:, 1] < 200) & (reg[:, 2] > 100) & (reg[:, 2] < 175)]
skin = tuple(int(v) for v in np.median(sk, axis=0))
pw = 580; pl = Image.open(os.path.join(B, "personaje", "plato-noquis.png")); pl = pl.resize((pw, int(pl.height * pw / pl.width)), Image.LANCZOS)
out = ch.copy(); cx = ch.width // 2 + 5; cy = 690; L = (110, 60, 45)
x0 = cx - pw // 2; y0 = cy - pl.height // 2
d = ImageDraw.Draw(out)
for x in (x0 + 55, x0 + pw - 55):
    d.ellipse((x - 55, cy - 10, x + 55, cy + 95), fill=skin + (255,), outline=L, width=4)
out.alpha_composite(pl, (x0, y0)); d = ImageDraw.Draw(out)
for x in (x0 + 60, x0 + pw - 60):
    d.rounded_rectangle((x - 17, cy - 75, x + 17, cy - 15), 17, fill=skin + (255,), outline=L, width=4)
    d.ellipse((x - 11, cy - 72, x + 11, cy - 55), fill=tuple(min(255, c + 20) for c in skin) + (255,))
out.save(os.path.join(B, "personaje", "presumida-plato.png")); print("ok")
