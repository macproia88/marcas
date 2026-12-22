"""Carrusel estilo los virales del año pasado: fotos reales, cartelito simple de Instagram en la primera (pedido de Juan 21/12)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A)); FL = os.path.join(B, "fotos-limpias")
FU = os.path.join(B, "alertas", "fuentes"); W, H = 1080, 1350
FOTOS = ["limpia-09.jpg", "limpia-10.jpg", "limpia-02.jpg", "hoy-caminito.jpg", "limpia-01.jpg", "limpia-07.jpg"]
def cuadro(fn):
    im = ImageOps.exif_transpose(Image.open(os.path.join(FL, fn))).convert("RGB")
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.55))
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.04)).enhance(1.08)
for i, fn in enumerate(FOTOS):
    im = cuadro(fn)
    if i == 0:
        d = ImageDraw.Draw(im); fo = ImageFont.truetype(os.path.join(FU, "Poppins-Bold.ttf"), 40)
        y = 830
        for t in ("Se liberó mañana miércoles 23", "$130.000 hasta 15 personas!!", "Sale menos de $9.000 por persona", "Etiquetá a tu grupo!"):
            w = d.textlength(t, font=fo)
            d.rounded_rectangle(((W - w) / 2 - 22, y - 8, (W + w) / 2 + 22, y + 60), radius=14, fill=(0, 0, 0))
            d.text(((W - w) / 2, y), t, font=fo, fill=(255, 255, 255)); y += 70
    im.save(os.path.join(A, f"c{i+1}.jpg"), quality=93)
