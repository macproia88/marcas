"""Historia de recomendación a @quintalosfresno (pedido de Juan). Foto sacada de captura de su IG."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "..", "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H = 1080, 1920; AMAR, BL = (255, 214, 0), (255, 255, 255)
import cv2, numpy as np
foto = Image.open("/mnt/user-data/uploads/6e655083-image.jpg").convert("RGB").crop((0, 405, 1080, 1485))
a = cv2.cvtColor(np.array(foto), cv2.COLOR_RGB2BGR); m = np.zeros(a.shape[:2], np.uint8)
cv2.rectangle(m, (890, 25), (1050, 135), 255, -1); cv2.circle(m, (999, 1000), 48, 255, -1)
a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA); foto = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
bajo = foto.resize((1920, 1920)).crop((420, 0, 1500, 1920)).filter(ImageFilter.GaussianBlur(30))
im = ImageEnhance.Brightness(bajo).enhance(0.55); im.paste(foto, (0, 520))
d = ImageDraw.Draw(im)
def c(y, t, fo, fill):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + 3, y + 3), t, font=fo, fill=(0, 0, 0)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
c(150, "Hoy estuvimos en", f(62, "Regular"), BL)
c(235, "LA MEJOR QUINTA", f(96), AMAR)
c(350, "DE ZONA NORTE", f(96), AMAR)
c(1660, "Gracias @quintalosfresno", f(52), BL)
c(1730, "por recibirnos. ¡Súper recomendable!", f(42, "Regular"), BL)
fo = f(50); t = "¡SÍGANLA!"; w = d.textlength(t, font=fo)
d.rounded_rectangle(((W - w) / 2 - 50, 1810, (W + w) / 2 + 50, 1895), radius=42, fill=(255, 112, 20)); d.text(((W - w) / 2, 1818), t, font=fo, fill=BL)
im.save(os.path.join(A, "historia-fresno.jpg"), quality=92)
