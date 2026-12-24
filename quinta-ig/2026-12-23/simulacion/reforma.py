"""Simulación de reforma sobre nuestras fotos: techo pintado blanco, paredes blanco cálido, muebles de cocina verde salvia,
cortinas de lino, piso de madera clara (vinílico SPC), puerta corrediza tipo granero, ropa de cama blanca.
Las sombras y la luz de la foto original se conservan. Es una simulación para decidir, no una foto real."""
import os, cv2, numpy as np
from PIL import Image, ImageOps
A = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(A, "..", "..", "2026-12-15", "casa-adentro")
rng = np.random.default_rng(7)
def cargar(p): return cv2.cvtColor(np.array(ImageOps.exif_transpose(Image.open(p)).convert("RGB")), cv2.COLOR_RGB2BGR)
def poly(shape, pts):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
def box(shape, x0, y0, x1, y1): return poly(shape, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def hsv(img): h, s, v = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)); return h.astype(int), s.astype(int), v.astype(int)
def limpiar(m, cerrar=11, k=2.5):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cerrar, cerrar)))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), k)[..., None]
def pintar(img, mask, rgb, keep_tex=0.35, bright=1.0):
    """Pinta con un color conservando luz/sombra (luminancia) y algo de textura."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    col = cv2.cvtColor(np.uint8([[rgb[::-1]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    L = lab[..., 0]; Lm = np.median(L[mask[..., 0] > 0.5]) if (mask > 0.5).any() else 128
    nl = np.clip(col[0] * bright + (L - Lm) * keep_tex, 0, 255)
    new = np.dstack([nl, np.full_like(L, col[1]), np.full_like(L, col[2])])
    out = lab * (1 - mask) + new * mask
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
def textura_madera(w, h, tabla=170, base=(184, 146, 102)):
    t = np.zeros((h, w, 3), np.float32); x = 0
    while x < w:
        tono = rng.uniform(0.8, 1.12); col = np.array(base[::-1], np.float32) * tono
        ancho = tabla; t[:, x:x + ancho] = col
        veta = cv2.GaussianBlur(rng.normal(0, 1, (h // 8, max(2, ancho // 8))).astype(np.float32), (0, 0), sigmaX=0.6, sigmaY=6)
        veta = cv2.resize(veta, (min(ancho, w - x), h))[..., None] * 16
        t[:, x:x + ancho] += veta; t[:, x:x + 3] *= 0.6                     # junta entre tablas
        for yj in range(rng.integers(0, 900), h, int(rng.integers(900, 1400))): t[yj:yj + 3, x:x + ancho] *= 0.8
        x += ancho
    return np.clip(t, 0, 255).astype(np.uint8)
def piso_madera(img, quad_dst, mask, fuerza=0.95):
    h, w = img.shape[:2]; tex = textura_madera(1400, 2400, tabla=120)
    src = np.float32([[0, 0], [1400, 0], [1400, 2400], [0, 2400]])
    H = cv2.getPerspectiveTransform(src, np.float32(quad_dst)); warp = cv2.warpPerspective(tex, H, (w, h), flags=cv2.INTER_LINEAR)
    L = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32), (0, 0), 14); Lm = np.median(L[mask[..., 0] > 0.5])
    sombra = np.clip(L / Lm, 0.45, 1.5)[..., None]
    new = np.clip(warp.astype(np.float32) * sombra, 0, 255)
    return np.clip(img * (1 - mask * fuerza) + new * mask * fuerza, 0, 255).astype(np.uint8)
def puerta_granero(img, quad):
    h, w = img.shape[:2]; W, Hh = 600, 1600; tex = textura_madera(W, Hh, tabla=100, base=(205, 175, 132)).astype(np.float32)
    for y0 in (40, Hh - 140): tex[y0:y0 + 100] *= 0.93; tex[y0:y0 + 4] *= 0.75; tex[y0 + 96:y0 + 100] *= 0.75   # travesaños
    cv2.line(tex, (30, Hh - 140), (W - 30, 140), (100, 132, 165), 70)                                              # diagonal Z
    tex[:, :6] *= 0.6; tex[:, -6:] *= 0.6
    tex = tex * np.linspace(1.08, 0.9, W)[None, :, None]                                                             # luz de la izquierda
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]]), np.float32(quad))
    warp = cv2.warpPerspective(np.clip(tex, 0, 255).astype(np.uint8), H, (w, h))
    m = cv2.warpPerspective(np.full((Hh, W), 255, np.uint8), H, (w, h)); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    out = (img * (1 - m) + warp * m).astype(np.uint8)
    (x0, y0), (x1, y1) = quad[0], quad[1]; ext = int((x1 - x0) * 0.35)                                               # riel negro arriba
    cv2.line(out, (int(x0 - ext * 0.2), int(y0 - 18)), (int(x1 + ext), int(y1 - 18)), (25, 25, 25), 10, cv2.LINE_AA)
    for (px, py) in ((x0 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.2), (x0 + (x1 - x0) * 0.8, y0 + (y1 - y0) * 0.8)):
        cv2.circle(out, (int(px), int(py - 6)), 14, (25, 25, 25), -1, cv2.LINE_AA)
    return out
def comparar(nombre, antes, despues):
    cv2.imwrite(os.path.join(A, f"{nombre}-reforma.jpg"), despues, [cv2.IMWRITE_JPEG_QUALITY, 93])
    hh = 900; a = cv2.resize(antes, (int(antes.shape[1] * hh / antes.shape[0]), hh)); d = cv2.resize(despues, (a.shape[1], hh))
    comp = np.hstack([a, np.full((hh, 14, 3), 255, np.uint8), d])
    for t, x in (("HOY", 20), ("CON LA REFORMA", a.shape[1] + 34)):
        cv2.putText(comp, t, (x, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 6, cv2.LINE_AA); cv2.putText(comp, t, (x, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.imwrite(os.path.join(A, f"{nombre}-hoy-vs-reforma.jpg"), comp, [cv2.IMWRITE_JPEG_QUALITY, 90])
BLANCO, TECHO, SALVIA, LINO = (238, 233, 222), (226, 221, 211), (150, 166, 138), (234, 226, 208)
# ---------------- COCINA ----------------
im = cargar(os.path.join(C, "cocina-1.jpg")); r = im.copy(); h, s, v = hsv(im)
techo = poly(im.shape, [(0, 0), (720, 0), (720, 120), (560, 180), (500, 335), (440, 345), (130, 350), (80, 305), (0, 305)]) & ~box(im.shape, 555, 125, 720, 400)
r = pintar(r, limpiar(techo, 7, 1.5), TECHO, keep_tex=0.62)
mueb = box(im.shape, 155, 345, 345, 445) | box(im.shape, 155, 565, 355, 682)
r = pintar(r, limpiar(mueb, 3, 1.2), SALVIA, keep_tex=0.6, bright=0.95)
cort = box(im.shape, 540, 90, 720, 1030) & (h >= 10) & (h <= 38) & (s > 40)
r = pintar(r, limpiar(cort, 15, 3), LINO, keep_tex=0.45)
pared = (box(im.shape, 0, 305, 152, 740) | box(im.shape, 152, 345, 470, 566) | box(im.shape, 470, 320, 545, 1000)) & (s < 90) & (v > 60) & ~box(im.shape, 355, 440, 455, 565) & ~box(im.shape, 0, 330, 45, 720) & ~mueb
r = pintar(r, limpiar(pared, 9, 2), BLANCO, keep_tex=0.35)
piso = poly(im.shape, [(0, 700), (300, 688), (540, 700), (590, 1030), (430, 1030), (430, 1280), (0, 1280)]) & (s < 120) & (v > 45)
mesa = poly(im.shape, [(298, 612), (540, 612), (540, 735), (298, 735)]) | box(im.shape, 312, 700, 352, 965) | box(im.shape, 478, 700, 565, 905) | box(im.shape, 375, 700, 480, 800) | box(im.shape, 100, 670, 165, 745)
piso &= ~mesa
r = piso_madera(r, [(250, 520), (420, 520), (1500, 1280), (-700, 1280)], limpiar(piso, 9, 2))
comparar("cocina", im, r)
# ---------------- COMEDOR ----------------
im = cargar(os.path.join(C, "comedor-editada-luz.jpg")); r = im.copy(); h, s, v = hsv(im)
k = 1 / 0.349
mueb = box(im.shape, int(678 * k), 0, int(818 * k), int(82 * k)) | box(im.shape, int(658 * k), int(163 * k), int(785 * k), int(238 * k))
r = pintar(r, limpiar(mueb, 3, 1.5), SALVIA, keep_tex=0.6, bright=0.95)
pared = box(im.shape, 0, 0, int(760 * k), int(255 * k)) & (s < 45) & (v > 90)
pared &= ~box(im.shape, int(310 * k), int(15 * k), int(470 * k), int(205 * k)) & ~box(im.shape, int(0 * k), int(170 * k), int(240 * k), int(330 * k)) & ~box(im.shape, int(280 * k), int(150 * k), int(540 * k), int(370 * k))
r = pintar(r, limpiar(pared, 11, 3), BLANCO, keep_tex=0.40)
r = puerta_granero(r, [(1440, 40), (1700, 30), (1660, 720), (1478, 705)])
comparar("comedor", im, r)
# ---------------- DORMITORIO ----------------
im = cargar(os.path.join(C, "habitacion.jpg")); r = im.copy(); h, s, v = hsv(im)
techo = poly(im.shape, [(0, 0), (724, 0), (724, 400), (600, 372), (500, 400), (330, 405), (0, 325)]) & (((h <= 30) & (s > 40)) | (v < 90))
r = pintar(r, limpiar(techo, 9, 1.5), TECHO, keep_tex=0.62)
camas = (poly(im.shape, [(0, 700), (470, 698), (724, 850), (724, 1050), (300, 1150), (0, 1200)]) | box(im.shape, 20, 615, 365, 670)) & (s < 115) & (v > 80)
r = pintar(r, limpiar(camas, 9, 2), (232, 229, 222), keep_tex=0.85)
comparar("dormitorio", im, r)
