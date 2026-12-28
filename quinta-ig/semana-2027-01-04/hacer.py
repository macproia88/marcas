"""Semana 4-10 de enero 2027. Casa completa toda la semana; quinta de día libre lun 4-vie 8 y dom 10 (sáb 9 alquilado).
Sin precios ni WhatsApp. Historias: una foto a pantalla completa, degradé, título grande, pastillas."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A)
FU = os.path.join(B, "herramientas", "fuentes")
F = lambda n, s: ImageFont.truetype(os.path.join(FU, n), s)
NAR, BL, OSC = (244, 123, 32), (255, 255, 255), (18, 18, 18)
def ph(rel): return os.path.join(B, rel)
def foto(p, W, H, cy=0.5):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, cy))
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.08)).enhance(1.03)
def degrade(im, arriba, abajo):
    W, H = im.size; g = Image.new("L", (1, H), 0)
    for y in range(H):
        a = 0
        if y < arriba: a = int(200 * (1 - y / arriba) ** 1.3)
        if y > H - abajo: a = max(a, int(210 * ((y - (H - abajo)) / abajo) ** 1.3))
        g.putpixel((0, y), a)
    sombra = Image.new("RGB", (W, H), (0, 0, 0)); im.paste(sombra, (0, 0), g.resize((W, H)))
    return im
def ajustar(d, t, fuente, s, maxw):
    while d.textlength(t, font=F(fuente, s)) > maxw and s > 30: s -= 2
    return F(fuente, s)
def texto_c(d, W, y, t, fo, fill, sombra=True):
    w = d.textlength(t, font=fo); x = (W - w) / 2
    if sombra: d.text((x + 4, y + 4), t, font=fo, fill=(0, 0, 0))
    d.text((x, y), t, font=fo, fill=fill)
def pastilla(d, W, y, t, s, fill, fo_name="Poppins-Medium.ttf", color=BL):
    fo = ajustar(d, t, fo_name, s, W - 160); w = d.textlength(t, font=fo); h = fo.size
    d.rounded_rectangle(((W - w) / 2 - 36, y, (W + w) / 2 + 36, y + h * 1.75), radius=int(h * 0.9), fill=fill)
    d.text(((W - w) / 2, y + h * 0.33), t, font=fo, fill=color)
    return y + h * 1.75
def placa(src, W, H, t1, t2, sub, pills, cta="Escribinos por mensaje", cy=0.5):
    im = degrade(foto(ph(src), W, H, cy), int(H * 0.40), int(H * 0.38)); d = ImageDraw.Draw(im, "RGBA")
    k = W / 1080; top = int((150 if H > 1500 else 70) * k)
    texto_c(d, W, top, "Quinta El Florido", F("Lora-Italic-Variable.ttf", int(50 * k)), BL, sombra=False)
    y = top + int(85 * k)
    fo = ajustar(d, t1, "Poppins-Bold.ttf", int(118 * k), W - 110); texto_c(d, W, y, t1, fo, BL); y += int(fo.size * 1.12)
    if t2:
        fo = ajustar(d, t2, "Poppins-Bold.ttf", int(118 * k), W - 110); texto_c(d, W, y, t2, fo, NAR); y += int(fo.size * 1.28)
    if sub:
        fo = ajustar(d, sub, "Poppins-Medium.ttf", int(44 * k), W - 120); texto_c(d, W, y, sub, fo, BL)
    yb = H - (190 if H > 1500 else 80) - int(110 * k) - len(pills) * int(78 * k)
    for p in pills: yb = pastilla(d, W, yb, p, int(42 * k), (15, 15, 15, 215)) + int(16 * k)
    if cta: pastilla(d, W, yb + int(14 * k), cta, int(52 * k), NAR, "Poppins-Bold.ttf")
    return im
def guardar(im, n): im.save(os.path.join(A, n), quality=92); print(n)

# ---------- HISTORIAS 1080x1920 ----------
H = [("h-03.jpg", "fotos-marca/nueva-21.jpg", "MAÑANA LUNES", "LIBRE", "Quinta de día · hasta 15 personas", ["Lun 4 al Vie 8 de enero"]),
     ("h-04.jpg", "fotos-marca/nueva-18.jpg", "MAÑANA MARTES", "LIBRE", "Quinta de día · hasta 15 personas", ["Mar 5 · Mié 6 · Jue 7 · Vie 8"]),
     ("h-05.jpg", "fotos-marca/limpia-01.jpg", "¿JUNTADA", "CON AMIGAS?", "Pileta, quincho y parrilla para tu grupo", ["Libres: mié 6 · jue 7 · vie 8"]),
     ("h-06.jpg", "2026-12-23/premium/premium-2.jpg", "CUMPLE", "EN LA PILETA", "Solo tu grupo · hasta 15 personas", ["Libres: jue 7 · vie 8"]),
     ("h-07.jpg", "fotos-marca/limpia-07.jpg", "ÚLTIMO LIBRE", "DE LA SEMANA", "Quinta de día · a 1 hora de Capital", ["Viernes 8 de enero"]),
     ("h-08.jpg", "fotos-marca/nueva-20.jpg", "SÁBADO", "COMPLETO", "¡Gracias!", ["Domingo 10 libre · quinta de día"]),
     ("h-09.jpg", "fotos-marca/nueva-25.jpg", "MAÑANA DOMINGO", "LIBRE", "Quinta de día · hasta 15 personas", ["A 600 m de la autopista"]),
     ("h-10.jpg", "2026-12-23/premium/premium-1.jpg", "ENERO", "SE LLENA", "Quinta de día · para pasar el día", ["Libres: lun 11 al vie 15"])]
for n, src, t1, t2, sub, pills in H: guardar(placa(src, 1080, 1920, t1, t2, sub, pills), n)

# ---------- FEED 1080x1350 ----------
car = [("car-04-1.jpg", "2026-12-23/premium/premium-8.jpg", "Enero en la", "quinta de día", "Solo tu grupo · hasta 15 personas", ["Esta semana: mar 5 al vie 8"], "Deslizá  >"),
       ("car-04-2.jpg", "2026-12-23/premium/premium-3.jpg", "Pileta", "con escalones", "Para grandes y chicos", ["Pasto, sol y sombra"], None),
       ("car-04-3.jpg", "2026-12-23/premium/premium-1.jpg", "2 quinchos", "de paja", "Galería y parrilla", ["Para el asado con tu grupo"], None),
       ("car-04-4.jpg", "fotos-dia/dia-parque-sombra-4k.jpg", "Parque", "con sombra", "Juegos de madera para los chicos", ["No se duerme · solo para el día"], None),
       ("car-04-5.jpg", "fotos-marca/limpia-06.jpg", "A 1 hora", "de Capital", "A 600 m de la autopista", ["Quedan pocas fechas en enero"], "Escribinos por mensaje")]
for n, src, t1, t2, sub, pills, cta in car: guardar(placa(src, 1080, 1350, t1, t2, sub, pills, cta), n)
guardar(placa("fotos-marca/hoy-casa.jpg", 1080, 1350, "Casa", "COMPLETA", "¡Gracias! Hasta mitad de enero", ["Quinta de día libre:", "Mié 6 · Jue 7 · Vie 8"]), "post-05-casa-completa.jpg")
guardar(placa("fotos-marca/nueva-22.jpg", 1080, 1350, "MAÑANA VIERNES", "LIBRE", "Quinta de día · hasta 15 personas", ["¿Pileta o ventilador?"]), "post-07-manana-viernes.jpg")
guardar(placa("fotos-marca/limpia-08.jpg", 1080, 1350, "Semana que viene", "LIBRE", "Quinta de día · lun 11 al vie 15", ["Cumples · amigas · familia", "Quedan pocas fechas en enero"]), "post-10-semana-libre.jpg")

# ---------- REEL 1080x1920, ~10 s ----------
R = [("fotos-marca/limpia-10.jpg", "POV: vacaciones de enero", "sin valijas ni ruta", []),
     ("fotos-marca/limpia-02.jpg", "Pileta para", "tu grupo", ["Hasta 15 personas"]),
     ("fotos-marca/nueva-23.jpg", "Quincho, parrilla", "y sombra", []),
     ("hoy-caminito", "A 1 hora", "de Capital", ["A 600 m de la autopista"])]
tmp = os.path.join(A, "_reel"); os.makedirs(tmp, exist_ok=True); partes = []
for i, (src, t1, t2, pills) in enumerate(R):
    src = "fotos-marca/hoy-caminito.jpg" if src == "hoy-caminito" else src
    cta = "Escribinos por mensaje" if i == len(R) - 1 else None
    big = placa(src, 1080, 1920, t1, t2, None, pills, cta)
    big = big.resize((1188, 2112), Image.LANCZOS); fp = os.path.join(tmp, f"r{i}.png"); big.save(fp)
    out = os.path.join(tmp, f"r{i}.mp4"); partes.append(out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", fp, "-t", "2.5", "-vf",
        "zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=75:s=1080x1920:fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in partes))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(B, "musica", "verano-1.m4a"),
    "-map", "0:v", "-map", "1:a", "-shortest", "-af", "afade=t=out:st=9:d=1", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast",
    "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-b:a", "128k", "-movflags", "+faststart",
    os.path.join(A, "reel-06-enero-sin-valijas.mp4")], check=True)
print("reel ok")
