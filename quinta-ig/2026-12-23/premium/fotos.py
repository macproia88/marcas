"""Mejora 'premium' real de fotos: balance de blancos, sombras/luces (CLAHE + curva), vibrancia selectiva (cielo, pileta, pasto),
reducción de ruido suave, nitidez, recorte 4:5. Sin reemplazar cielos ni inventar nada."""
import os, sys, cv2, numpy as np
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A))
FOTOS = [("fotos-limpias/limpia-09.jpg", 0.55), ("fotos-limpias/limpia-10.jpg", 0.6), ("fotos-limpias/limpia-02.jpg", 0.5),
         ("fotos-limpias/hoy-caminito.jpg", 0.5), ("2026-12-15/casa-adentro/comedor-editada-luz.jpg", 0.5),
         ("2026-12-15/casa-adentro/habitacion-a-alfombra.jpg", 0.5), ("2026-12-15/casa-adentro/casa-pileta.jpg", 0.6), ("fotos-limpias/limpia-08.jpg", 0.55)]
def mejorar(img):
    f = img.astype(np.float32) / 255
    # 1) balance de blancos (gray world al 50%)
    # 1) balance de blancos solo con lo que debería ser neutro (gris/blanco), corrección máx. ±6%
    hsv0 = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); neu = (hsv0[..., 1] < 40) & (hsv0[..., 2] > 120)
    if neu.sum() > 2000:
        m = f[neu].mean(0); g = m.mean(); f = f * np.clip(g / m, 0.94, 1.06)
    f = np.clip(f, 0, 1)
    # 2) contraste local: CLAHE suave sobre L
    lab = cv2.cvtColor((f * 255).astype(np.uint8), cv2.COLOR_BGR2LAB); L, a, b = cv2.split(lab)
    L2 = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(L); L = cv2.addWeighted(L, 0.4, L2, 0.6, 0)
    # 3) curva: levanta sombras, cuida luces
    x = np.arange(256) / 255.0; curva = np.clip(255 * (x + 0.10 * x * (1 - x) * 2 - 0.06 * np.maximum(0, x - 0.8) / 0.2), 0, 255).astype(np.uint8)
    L = cv2.LUT(L, curva)
    img = cv2.cvtColor(cv2.merge([L, a, b]), cv2.COLOR_LAB2BGR)
    # 4) vibrancia selectiva en HSV: más color donde hay poco; un toque extra en azules (cielo/pileta) y verdes (pasto)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = cv2.split(hsv)
    boost = 1 + 0.28 * (1 - s / 255)
    azul = ((h > 85) & (h < 115)).astype(np.float32); verde = ((h > 30) & (h < 80)).astype(np.float32)
    s = np.clip(s * boost * (1 + 0.10 * azul + 0.20 * verde), 0, 255)
    img = cv2.cvtColor(cv2.merge([h, s, v]).astype(np.uint8), cv2.COLOR_HSV2BGR)
    # 5) ruido y nitidez
    img = cv2.fastNlMeansDenoisingColored(img, None, 3, 3, 5, 15)
    bl = cv2.GaussianBlur(img, (0, 0), 1.4); img = cv2.addWeighted(img, 1.45, bl, -0.45, 0)
    return img
def fit45(img, cy):
    hgt, wid = img.shape[:2]; tw, th = 1080, 1350; s = max(tw / wid, th / hgt)
    img = cv2.resize(img, (int(wid * s + .5), int(hgt * s + .5)), interpolation=cv2.INTER_LANCZOS4)
    hh, ww = img.shape[:2]; x = (ww - tw) // 2; y = int(min(max(0, cy * hh - th / 2), hh - th)); return img[y:y + th, x:x + tw]
pares = []
for i, (fn, cy) in enumerate(FOTOS):
    src = cv2.imread(os.path.join(B, fn)); antes = fit45(src, cy); despues = fit45(mejorar(src), cy)
    cv2.imwrite(os.path.join(A, f"premium-{i+1}.jpg"), despues, [cv2.IMWRITE_JPEG_QUALITY, 94])
    comp = np.hstack([antes, np.full((1350, 16, 3), 255, np.uint8), despues])
    cv2.putText(comp, "ANTES", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 5); cv2.putText(comp, "DESPUES", (1126, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 5)
    cv2.imwrite(os.path.join(A, f"antes-despues-{i+1}.jpg"), cv2.resize(comp, (1088, 675)), [cv2.IMWRITE_JPEG_QUALITY, 90])
