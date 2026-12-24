"""Simulación de reforma (solo colores/terminaciones): paredes blanco cálido, techo de madera con pátina clara,
ropa de cama blanca, cortinas crudas, muebles de cocina verde salvia, piso cocina tono cemento claro.
Es una simulación aproximada para decidir, no una foto real."""
import os, cv2, numpy as np
from PIL import Image, ImageOps
A = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(A, "..", "..", "2026-12-15", "casa-adentro")
def cargar(p):
    return cv2.cvtColor(np.array(ImageOps.exif_transpose(Image.open(p)).convert("RGB")), cv2.COLOR_RGB2BGR)
def suave(m, k=7, cerrar=15):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (cerrar, cerrar)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), k)[..., None]
def teñir(img, mask, L_mul, L_add, a, b):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    nuevo = lab.copy(); nuevo[..., 0] = np.clip(lab[..., 0] * L_mul + L_add, 0, 255); nuevo[..., 1] = a; nuevo[..., 2] = b
    out = lab * (1 - mask) + nuevo * mask
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
def region(shape, y0=0, y1=1, x0=0, x1=1):
    h, w = shape[:2]; m = np.zeros((h, w), bool); m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = True; return m
def hsv(img):
    hh, ss, vv = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)); return hh.astype(int), ss.astype(int), vv.astype(int)
def techo(img, y1):
    h, s, v = hsv(img); m = region(img.shape, 0, y1) & (((h <= 28) & (s > 45)) | (v < 70))
    return teñir(img, suave(m, 3, 25), 0.45, 125, 131, 141)        # pino con pátina blanca, apenas cálido
def paredes(img, excl=None, ymin=0, ymax=1):
    h, s, v = hsv(img); m = (((h >= 85) & (h <= 135) & (s < 140)) | (s < 28)) & (v > 70) & region(img.shape, ymin, ymax)
    if excl is not None: m &= ~excl
    return teñir(img, suave(m, 4), 0.55, 112, 129, 134)       # blanco tiza cálido
def cortinas(img, reg):
    h, s, v = hsv(img); m = reg & (h >= 12) & (h <= 36) & (s > 45) & (v > 80)
    return teñir(img, suave(m, 4), 0.6, 95, 129, 138)        # lino crudo
def salvia(img, reg):
    h, s, v = hsv(img); m = reg & (h >= 4) & (h <= 26) & (s > 60)
    return teñir(img, suave(m, 2), 0.9, 22, 121, 135)       # verde salvia
def piso_cemento(img, y0):
    h, s, v = hsv(img); m = region(img.shape, y0, 1) & (h <= 35) & (s < 95) & (v > 115)
    return teñir(img, suave(m, 5, 31), 0.8, 20, 128, 131)        # porcelanato símil cemento claro
def guardar(nombre, antes, despues):
    cv2.imwrite(os.path.join(A, f"{nombre}-simulacion.jpg"), despues, [cv2.IMWRITE_JPEG_QUALITY, 93])
    h = 900; a = cv2.resize(antes, (int(antes.shape[1] * h / antes.shape[0]), h)); d = cv2.resize(despues, (a.shape[1], h))
    comp = np.hstack([a, np.full((h, 14, 3), 255, np.uint8), d])
    for t, x in (("HOY", 20), ("ASI QUEDARIA", a.shape[1] + 34)):
        cv2.putText(comp, t, (x, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 6); cv2.putText(comp, t, (x, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 2)
    cv2.imwrite(os.path.join(A, f"{nombre}-antes-despues.jpg"), comp, [cv2.IMWRITE_JPEG_QUALITY, 90])
# Cocina 1 (cortina amarilla, muebles de madera)
im = cargar(os.path.join(C, "cocina-1.jpg")); r = techo(im, 0.30)
r = salvia(r, region(im.shape, 0.265, 0.355, 0.2, 0.48) | region(im.shape, 0.435, 0.53, 0.2, 0.5))
r = cortinas(r, region(im.shape, 0.05, 0.85, 0.74, 1)); r = paredes(r, ymin=0.2, ymax=0.5, excl=region(im.shape, 0, 1, 0.25, 0.75))
guardar("cocina", im, r)
# Cocina 2 (heladera, baño)
im = cargar(os.path.join(C, "cocina-2.jpg")); r = techo(im, 0.30)
r = salvia(r, region(im.shape, 0.26, 0.37, 0.66, 1) | region(im.shape, 0.43, 0.56, 0.66, 1))
r = paredes(r, ymin=0.2, ymax=0.5, excl=region(im.shape, 0.2, 0.8, 0.25, 0.55))
guardar("cocina-2", im, r)
# Comedor
im = cargar(os.path.join(C, "comedor-editada-luz.jpg")); r = paredes(im, ymax=0.75)
r = salvia(r, region(im.shape, 0.0, 0.25, 0.9, 1) | region(im.shape, 0.38, 0.62, 0.9, 1)); r = piso_cemento(r, 0.55)
guardar("comedor", im, r)
# Dormitorio (techo naranja)
im = cargar(os.path.join(C, "habitacion.jpg")); r = techo(im, 0.36)
guardar("dormitorio", im, r)
# Dormitorio del entrepiso (foto sin el aire)
im = cargar("/tmp/aire/habitacion-sin-aire.jpg"); r = im.copy()
h, s, v = hsv(r); m = region(im.shape, 0, 0.25) & (h >= 3) & (h <= 25) & (s > 60); r = teñir(r, suave(m, 3), 0.5, 110, 131, 140)
guardar("entrepiso", im, r)
