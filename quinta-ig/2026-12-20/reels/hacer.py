"""Reels del plan de crecimiento (20/12): POV oficina (+ versión de prueba) y 'señales de que necesitás un día de quinta'.
Solo material real de la quinta (videos originales), Poppins, sin precio ni WhatsApp."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A)); T = "/tmp/rp"; os.makedirs(T, exist_ok=True)
FU = os.path.join(B, "alertas", "fuentes"); O = os.path.join(B, "videos", "originales")
MUS = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (0, 0, 0)
V = {"puerta": "dd370f8f-WhatsApp_Video_2026-11-04_at_18.54.56.mp4", "camino": "6aaaa798-WhatsApp_Video_2026-11-04_at_18.54.56_1.mp4",
     "pileta": "d1902274-WhatsApp_Video_2025-12-12_at_09.27.46_1.mp4", "parque": "f676a1a9-WhatsApp_Video_2025-12-12_at_09.27.46.mp4"}
def envolver(d, t, fo, ancho):
    ls, l = [], ""
    for w in t.split():
        if d.textlength((l + " " + w).strip(), font=fo) > ancho: ls.append(l); l = w
        else: l = (l + " " + w).strip()
    return ls + [l]
def cartel(nombre, lineas, y=170, caja=True):
    """lineas: [(texto, tamaño, color)] centradas con caja blanca estilo TikTok o sombra."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, s, col in lineas:
        fo = f(s)
        for ln in envolver(d, t, fo, W - 90):
            w = d.textlength(ln, font=fo)
            if caja:
                d.rounded_rectangle(((W - w) / 2 - 18, y - 6, (W + w) / 2 + 18, y + s * 1.32), radius=14, fill=BL if col == NEG else (0, 0, 0, 170))
            else:
                d.text(((W - w) / 2 + 3, y + 3), ln, font=fo, fill=(0, 0, 0, 220))
            d.text(((W - w) / 2, y), ln, font=fo, fill=col); y += int(s * 1.38)
        y += 10
    p = f"{T}/{nombre}.png"; im.save(p); return p
def clip(nombre, src, ss, dur, vel=1.0, carteles=()):
    """src vertical u horizontal -> 720x1280. carteles: [(png, desde, hasta)] en tiempo del clip."""
    ins = ["-ss", str(ss), "-i", os.path.join(O, V[src])]
    fc = (f"[0:v]setpts=PTS/{vel},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
          f"eq=saturation=1.22:contrast=1.07:brightness=0.02,unsharp=5:5:0.8[v0]")
    prev = "v0"
    for k, (png, a, b) in enumerate(carteles):
        ins += ["-i", png]; fc += f";[{prev}][{k+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{k+1}]"; prev = f"v{k+1}"
    out = f"{T}/{nombre}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + f";[{prev}]format=yuv420p[o]", "-map", "[o]",
                    "-t", str(dur), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    return out
def unir(partes, musica, desde, salida):
    open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    tot = sum(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", x],
                                   capture_output=True, text=True).stdout.strip()) for x in partes)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-ss", str(desde), "-i", os.path.join(MUS, musica),
                    "-filter_complex", f"[1:a]atrim=0:{tot:.2f},afade=t=in:d=0.3,afade=t=out:st={tot-1.2:.2f}:d=1.2[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", salida], check=True)
CIERRE = [("Mandáselo a quien te debe una quinta 👀".replace(" 👀", ""), 44, NEG), ("Seguinos y escribinos por mensaje", 34, BL)]
# ---------- Reel A: POV oficina ----------
def pov(gancho, salida):
    c1 = cartel("a1" + salida[-6:-4], [(gancho, 52, NEG)], 200)
    c2 = cartel("a2", [("y podrías estar acá 👇".replace(" 👇", ""), 52, NEG)], 200)
    c3 = cartel("a3", [("Pileta, quincho y parque", 44, NEG)], 200)
    c4 = cartel("a4", CIERRE, 170)
    p = [clip("pa1" + salida[-6:-4], "puerta", 0, 4.5, 1.25, [(c1, 0, 2.6), (c2, 2.6, 4.5)]),
         clip("pa2", "pileta", 0.2, 3.5, 1.0, [(c3, 0, 3.5)]),
         clip("pa3", "camino", 0, 3.5, 1.2, []),
         clip("pa4", "pileta", 8.3, 3.8, 1.0, [(c4, 0.3, 4.0)])]
    unir(p, "energico/1077.mp3", 0, salida)
pov("POV: hacen 34° y estás en la oficina", os.path.join(A, "reel-pov-oficina.mp4"))
pov("Esto queda a 1 hora de Capital", os.path.join(A, "reel-prueba-1hora.mp4"))
# ---------- Reel B: señales ----------
S = ["Envidiás la pileta del vecino", "Tu ventilador ya no da más", "El grupo de amigas dice “hay que juntarnos” hace 3 meses"]
cb0 = cartel("b0", [("3 señales de que necesitás un día de quinta", 50, NEG)], 190)
cbs = [cartel(f"b{i+1}", [(f"{i+1}. {s}", 46, NEG)], 190) for i, s in enumerate(S)]
cb4 = cartel("b5", [("Si te pasaron las 3...", 46, NEG), ("te esperamos acá", 52, NEG)], 190)
cb5 = cartel("b6", CIERRE, 170)
pb = [clip("pb0", "parque", 18, 2.8, 1.2, [(cb0, 0, 2.8)]),
      clip("pb1", "camino", 0, 2.8, 1.2, [(cbs[0], 0, 2.8)]),
      clip("pb2", "camino", 2.5, 2.8, 1.0, [(cbs[1], 0, 2.8)]),
      clip("pb3", "puerta", 0, 3.4, 1.2, [(cbs[2], 0, 3.4)]),
      clip("pb4", "pileta", 0, 3.2, 1.0, [(cb4, 0, 3.2)]),
      clip("pb5", "parque", 22, 3.5, 1.1, [(cb5, 0.2, 3.5)])]
unir(pb, "alegre/1063.mp3", 0, os.path.join(A, "reel-senales.mp4"))
