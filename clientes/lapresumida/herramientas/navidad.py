"""Reel corto "Ya podés pedir para la cena de Navidad" (pedido de Juan, 10/12/2026).
Fiambres de Navidad: matambre, lengua, matambre relleno. Paleta festiva de marca: verde oliva, dorado, crema.
Cuando Juan mande fotos de lengua y matambre, ponerlas en FOTOS (si falta una, sale una placa de texto).
Uso: python3 navidad.py [--cuadros]  -> videos/navidad-v1.mp4
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from semana import B, serif, sans, centrado, degradado
from reel_club import cargar, logo_club  # noqa

W, H, FPS = 1080, 1920, 30
OLIVA, OLIVA2 = (46, 58, 38), (36, 46, 30)
DORADO, CREMA = (214, 178, 106), (250, 243, 230)
SALIDA = os.path.join(B, "videos", "navidad-v1.mp4")
LOGO = os.path.join(B, "..", "..", "tienda", "img", "logo-lp.jpg")

FOTOS = {  # producto -> foto (None = todavía no hay foto)
    "Matambre relleno": "fotos/full/Deb-Q3Gj6A_.jpg",
    "Lengua": None,
    "Matambre": None,
}


def fondo():
    L = Image.new("RGB", (W, H), OLIVA); d = ImageDraw.Draw(L)
    for k in range(0, H, 6):  # viñeta suave
        a = abs(k - H / 2) / (H / 2)
        d.line((0, k, W, k), fill=tuple(int(OLIVA[i] * (1 - 0.25 * a) + OLIVA2[i] * 0.25 * a) for i in range(3)), width=6)
    d.rectangle((40, 40, W - 40, H - 40), outline=DORADO, width=3)
    d.rectangle((56, 56, W - 56, H - 56), outline=(120, 104, 64), width=1)
    return L, d


def estrellas(d, cx, y):
    for dx in (-60, 0, 60):
        s = 14 if dx else 20
        d.polygon([(cx + dx, y - s), (cx + dx + s * 0.3, y - s * 0.3), (cx + dx + s, y), (cx + dx + s * 0.3, y + s * 0.3),
                   (cx + dx, y + s), (cx + dx - s * 0.3, y + s * 0.3), (cx + dx - s, y), (cx + dx - s * 0.3, y - s * 0.3)], fill=DORADO)


def logo_lp(L, cx, cy, r=110):
    lg = Image.open(LOGO).convert("RGB").resize((int(r * 1.7), int(r * 1.55)), Image.LANCZOS)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    disco = Image.new("RGB", (2 * r, 2 * r), (255, 255, 255)); disco.paste(lg, ((2 * r - lg.width) // 2, (2 * r - lg.height) // 2 + 4))
    L.paste(disco, (cx - r, cy - r), m); ImageDraw.Draw(L).ellipse((cx - r, cy - r, cx + r, cy + r), outline=DORADO, width=5)


def e_apertura():
    L, d = fondo(); logo_lp(L, W // 2, 560)
    estrellas(d, W // 2, 800)
    centrado(d, 860, "Navidad", serif(170, 600, it=True), DORADO)
    centrado(d, 1080, "LA MESA DE NOCHEBUENA", sans(40, "SemiBold"), CREMA)
    centrado(d, 1140, "hecha por La Presumida", sans(40, "Regular"), CREMA)
    return L, False


def e_producto(nombre, n):
    foto = FOTOS.get(nombre)
    if foto:
        L = cargar(foto, W, H, 0.3, 0.5)
        degradado(L, 1150, H, OLIVA2, 0, 245)
        d = ImageDraw.Draw(L)
        d.rectangle((40, 40, W - 40, H - 40), outline=DORADO, width=3)
        es_foto = True
    else:
        L, d = fondo(); estrellas(d, W // 2, 690); es_foto = False
    y = 1520 if foto else 840
    centrado(d, y - 70, f"0{n}", sans(38, "SemiBold"), DORADO)
    centrado(d, y, nombre, serif(132, 650), CREMA)
    centrado(d, y + 170, "Para la mesa de Navidad", sans(38, "Regular"), (225, 215, 190))
    return L, es_foto


def e_cierre():
    L, d = fondo(); logo_lp(L, W // 2, 430, 100)
    centrado(d, 620, "Ya podés pedir", serif(118, 650), CREMA)
    centrado(d, 760, "para la cena", serif(118, 650), CREMA)
    centrado(d, 900, "de Navidad", serif(130, 650, it=True), DORADO)
    estrellas(d, W // 2, 1110)
    d.rounded_rectangle((170, 1200, W - 170, 1330), 65, fill=DORADO)
    d.text((W // 2, 1265), "Encargalo con tiempo", font=sans(50, "SemiBold"), fill=OLIVA2, anchor="mm")
    centrado(d, 1420, "WhatsApp Florida 11 6546-4546", sans(40, "Regular"), CREMA)
    centrado(d, 1480, "WhatsApp Beccar 11 4401-0033", sans(40, "Regular"), CREMA)
    return L, False


ESCENAS = [(e_apertura, 2.6), (lambda: e_producto("Matambre", 1), 2.2), (lambda: e_producto("Lengua", 2), 2.2),
           (lambda: e_producto("Matambre relleno", 3), 2.4), (e_cierre, 4.6)]


def render(solo_cuadros=False):
    tmp = tempfile.mkdtemp(); partes = []
    for k, (fn, seg) in enumerate(ESCENAS):
        img, es_foto = fn(); p = f"{tmp}/{k}.png"; img.save(p)
        if solo_cuadros:
            img.convert("RGB").save(os.path.join(B, "videos", f"nav-cuadro-{k}.jpg"), quality=88); continue
        n = int(seg * FPS); q = f"{tmp}/{k}.tmp.mp4"
        z = 0.0016 if es_foto else 0.0007
        fades = ",fade=t=in:st=0:d=0.25" + (f",fade=t=out:st={seg-0.7}:d=0.7" if k == len(ESCENAS) - 1 else "")
        vf = (f"scale={W*2}:{H*2},zoompan=z='1+{z}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},format=yuv420p{fades}")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", vf, "-frames:v", str(n), "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", q], check=True)
        os.rename(q, f"{tmp}/{k}.mp4"); partes.append(f"{tmp}/{k}.mp4")
    if solo_cuadros: return
    total = sum(s for _, s in ESCENAS)
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/c.mp4"], check=True)
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_trattoria.py"), f"{tmp}/m.wav", str(total)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-af", f"afade=t=out:st={total-1.2}:d=1.2", "-shortest", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, total)


if __name__ == "__main__":
    render("--cuadros" in sys.argv)
