"""Nuevo ingreso 30/12: juego de mesa ratona + 4 puff tapizados (material de Shuli; precio $119.000 según Juan)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import piezas_v2 as pv, reels_wa1127 as r
r.W = os.path.join(pv.BASE, "fotos", "wa-1230")
TX = (31, 27, 22); MU = (122, 113, 104); VERDE = (47, 125, 79)

import subprocess
_tramo_video = r.tramo


def tramo_calidad(video, ini, dur, texto, sub, dst, tmp):
    """Fotos: zoom lento sobre la foto (mucho más nítida que el video de WhatsApp de 480 px).
    Videos: estabilizado, sin ruido y con más nitidez."""
    capa = r.capa_titulo(texto, sub); png = dst + ".png"; capa.save(png)
    src = os.path.join(r.W, video); fr = int(dur * 30)
    if video.endswith(".jpg"):
        from PIL import ImageOps
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        w, h = im.size; cw = int(h * 9 / 16)
        if cw > w: ch = int(w * 16 / 9); im = im.crop((0, (h - ch) // 2, w, (h - ch) // 2 + ch))
        else: im = im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h))
        big = dst + ".base.png"; im.resize((2160, 3840), Image.LANCZOS).save(big)
        vf = (f"zoompan=z='1+0.10*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,"
              "unsharp=5:5:0.5,eq=saturation=1.10:contrast=1.06:brightness=0.01")
        entrada = ["-loop", "1", "-t", str(dur), "-i", big]
    else:
        vf = ("deshake=rx=32:ry=32,hqdn3d=3:2:4:3,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
              "setsar=1,fps=30,unsharp=7:7:1.1:5:5:0.0,eq=saturation=1.12:contrast=1.08:brightness=0.02")
        entrada = ["-ss", str(ini), "-t", str(dur), "-i", src]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entrada, "-i", png, "-filter_complex",
                    f"[0:v]{vf}[v];[v][1:v]overlay=0:0,format=yuv420p", "-frames:v", str(fr), "-an",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", dst], check=True)


r.tramo = tramo_calidad
r.armar("1230-reel-puff-ratona.mp4", [
    ("f12.jpg", 0, 3.2, "NUEVO INGRESO", "Mesa ratona + 4 puff tapizados"),
    ("v2.mp4", 2.0, 3.0, "MADERA MACIZA", "Hecho en nuestro taller"),
    ("f9.jpg", 0, 2.6, "PUFF TAPIZADOS", "Con estante abajo"),
    ("f5.jpg", 0, 2.6, "PARA EL LIVING", "o la galería"),
], ("Juego completo\n$119.000", ["Efectivo o transferencia"] + r.DIR), "alegre")

out = os.path.join(pv.BASE, "img", "viral")
for k, src in []:  # carrusel ya armado
    rel = pv.a_estudio("wa-1230/" + src, f"puff-ratona-{k}.jpg", alto=0.62)
    L = Image.open(os.path.join(pv.F, rel)).convert("RGB"); d = ImageDraw.Draw(L)
    if k == 0:
        d.text((540, 80), "NUEVO INGRESO", font=r.f("InterDisplay-Black.otf", 84), fill=r.TERRA, anchor="ma")
        d.text((540, 185), "Mesa ratona + 4 puff tapizados", font=r.f("Inter-SemiBold.otf", 44), fill=TX, anchor="ma")
    else:
        d.text((540, 80), "JUEGO COMPLETO", font=r.f("InterDisplay-Black.otf", 80), fill=TX, anchor="ma")
        d.text((540, 180), "$119.000", font=r.f("InterDisplay-Black.otf", 110), fill=r.TERRA, anchor="ma")
    pv.sello(pv.firma(L)).save(os.path.join(out, f"1230-puff-{k}.jpg"), quality=93)
print("ok")
