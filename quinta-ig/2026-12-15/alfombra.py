"""Alfombra redonda con el logo de la quinta, puesta en perspectiva sobre el piso de la habitación (tapa el retoque del futón)."""
from PIL import Image, ImageDraw, ImageFont
import math, sys, numpy as np, cv2
FU = '../alertas/fuentes'
def f(s, n='Bold'): return ImageFont.truetype(f'{FU}/Poppins-{n}.ttf', s)
def alfombra(dst, out, gira=0):
    D = 1000; R = Image.new('RGBA', (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(R)
    AZ, CR = (40, 72, 100, 255), (224, 216, 196, 255)
    d.ellipse((0, 0, D - 1, D - 1), fill=AZ); d.ellipse((40, 40, D - 40, D - 40), outline=CR, width=14)
    T = Image.new('RGBA', (D, D), (0, 0, 0, 0)); t = ImageDraw.Draw(T)
    def c(s, y, fo, fill):
        w = t.textlength(s, font=fo); t.text(((D - w) / 2, y), s, font=fo, fill=fill)
    c('QUINTA', 250, f(80), CR); c('El Florido', 345, f(150), CR)
    for yy in (590, 640): t.line([(x, yy + 18 * math.sin(x / 40)) for x in range(250, 751)], fill=(130, 175, 200, 255), width=16)
    c('Gral. Rodríguez', 700, f(60, 'Regular'), CR)
    R.alpha_composite(T.rotate(gira, resample=Image.BICUBIC, translate=(95, 30)))
    a = np.array(R).astype(np.float32); n = cv2.GaussianBlur(np.random.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 1.2) * 22
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255); R = a.astype(np.uint8); R[..., 3] = cv2.GaussianBlur(R[..., 3], (0, 0), 2.5)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [D, 0], [D, D], [0, D]]), np.float32(dst))
    base = cv2.imread('casa-adentro/habitacion-a-editada-luz.jpg'); h, w = base.shape[:2]
    rug = cv2.warpPerspective(R, M, (w, h), flags=cv2.INTER_LANCZOS4); alpha = rug[..., 3].astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]; (x1, y1), (x2, y2) = (1470, 610), (1662, 845)
    lado = (xx - x1) * (y2 - y1) - (yy - y1) * (x2 - x1); cama = np.clip((lado / np.hypot(x2 - x1, y2 - y1) + 3) / 6, 0, 1)
    cama = np.where(yy > 845, np.clip((xx - 1672) / 4, 0, 1), cama)  # la cama va adelante de la alfombra
    alpha = (alpha * cama)[..., None]
    cx, cy = int(np.mean([p[0] for p in dst])), int(np.mean([p[1] for p in dst]))
    L = cv2.GaussianBlur(cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 60); luz = np.clip(L / L[cy, cx], 0.8, 1.2)[..., None]
    rgb = cv2.cvtColor(rug[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32) * luz * 0.9
    sh = cv2.GaussianBlur((alpha[..., 0] * 255).astype(np.uint8), (0, 0), 10).astype(np.float32); sh = np.roll(sh, 10, axis=0)[..., None] / 255 * 0.3
    o = base.astype(np.float32) * (1 - sh); o = o * (1 - alpha) + rgb * alpha
    cv2.imwrite(out, np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
if __name__ == '__main__':
    alfombra([[1520, 560], [2060, 860], [1960, 1070], [1400, 760]], 'casa-adentro/habitacion-a-alfombra.jpg', gira=28)
    im = Image.open('casa-adentro/habitacion-a-alfombra.jpg'); im.crop((1200, 350, 2200, 1150)).resize((500, 400)).save('/tmp/ed/alf3.jpg')
