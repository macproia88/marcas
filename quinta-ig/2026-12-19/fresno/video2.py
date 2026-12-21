"""Video de recomendación de @quintalosfresno, versión más dinámica (cortes rápidos, transiciones, textos que entran)."""
import os, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "..", "alertas", "fuentes"); T = "/tmp/fr2"; os.makedirs(T, exist_ok=True)
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (0, 0, 0)
U = "/mnt/user-data/uploads/"
# (archivo, y0 de la foto en la captura, chica arriba, grande abajo)
FOTOS = [("6e655083", 405, "Hoy estuvimos en", None), ("9e30d5a9", 405, None, "QUINCHO DE PAJA"),
         ("2490bb9c", 512, None, "SALÓN DE 60 m²"), ("e4cc2b53", 512, None, "NI LA LLUVIA TE PARA"),
         ("bc2c6932", 405, None, "PILETA + SOL"), ("01b7965c", 405, None, "DECK Y MUCHO VERDE")]
def limpia(p, y0):
    im = Image.open(U + p + "-image.jpg").convert("RGB").crop((0, y0, 1080, y0 + 1080))
    a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); m = np.zeros(a.shape[:2], np.uint8)
    cv2.rectangle(m, (880, 25), (1050, 135), 255, -1); cv2.circle(m, (999, 998), 48, 255, -1)
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.15)  # un poco más de color
def base(foto):  # llena 9:16 con la foto recortada (sin franjas)
    return foto.resize((H, H)).crop(((H - W) // 2, 0, (H + W) // 2, H))
def txt(d, x, y, t, fo, fill, sombra=4):
    w = d.textlength(t, font=fo); x = (W - w) / 2 if x is None else x
    d.text((x + sombra, y + sombra), t, font=fo, fill=(0, 0, 0, 220)); d.text((x, y), t, font=fo, fill=fill)
def cinta(t, s=58):  # cinta amarilla con texto negro
    fo = f(s); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = d.textlength(t, font=fo)
    d.rectangle(((W - w) / 2 - 26, 0, (W + w) / 2 + 26, s * 1.55), fill=AMAR); d.text(((W - w) / 2, s * 0.08), t, font=fo, fill=NEG)
    return im.crop((0, 0, W, int(s * 1.6)))
segs = []; DUR = 2.3
for i, (p, y0, chica, grande) in enumerate(FOTOS):
    b = base(limpia(p, y0)); b.save(f"{T}/b{i}.png"); n = int(DUR * FPS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(260): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * (1 - y / 260))))
    for y in range(H - 330, H): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (y - H + 330) / 330)))
    txt(d, None, 60, "@quintalosfresno", f(40), BL, 3)
    if i == 0:
        d.rectangle((0, 340, W, 610), fill=(0, 0, 0, 120))
        txt(d, None, 360, chica, f(46, "Regular"), BL); txt(d, None, 425, "LA MEJOR QUINTA", f(64), AMAR); txt(d, None, 510, "DE ZONA NORTE", f(64), AMAR)
    ov.save(f"{T}/o{i}.png")
    ins = ["-loop", "1", "-i", f"{T}/b{i}.png", "-i", f"{T}/o{i}.png"]
    fc = (f"[0:v]scale={W*2}:{H*2},zoompan=z='1.0+0.12*on/{n}':x='iw/2-(iw/zoom/2)+{(-1)**i*40}*on/{n}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[z];"
          f"[z][1:v]overlay[a]")
    last = "a"
    if grande:  # cinta que entra desde la izquierda
        cinta(grande).save(f"{T}/c{i}.png"); ins += ["-loop", "1", "-i", f"{T}/c{i}.png"]
        fc += f";[{last}][2:v]overlay=x='min(0,-W+W*t/0.25)':y=1030[c]"; last = "c"
    fc += f";[{last}]format=yuv420p[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", f"{T}/s{i}.mp4"], check=True)
    segs.append((f"{T}/s{i}.mp4", DUR))
# cierre
fin = ImageEnhance.Brightness(base(limpia("2490bb9c", 512)).filter(ImageFilter.GaussianBlur(16))).enhance(0.45); d = ImageDraw.Draw(fin)
txt(d, None, 400, "Gracias", f(58, "Regular"), BL); txt(d, None, 480, "@quintalosfresno", f(64), AMAR)
txt(d, None, 580, "por recibirnos", f(42, "Regular"), BL); txt(d, None, 660, "¡SÚPER", f(80), BL); txt(d, None, 755, "RECOMENDABLE!", f(80), BL)
fo = f(54); t = "¡SÍGANLA! 👉"; t = "¡SÍGANLA!"; w = d.textlength(t, font=fo)
d.rounded_rectangle(((W - w) / 2 - 50, 900, (W + w) / 2 + 50, 1000), radius=50, fill=NAR); d.text(((W - w) / 2, 912), t, font=fo, fill=BL)
fin.save(f"{T}/fin.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{T}/fin.png", "-vf",
                f"scale={W*2}:{H*2},zoompan=z='1.08-0.08*on/90':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s={W}x{H}:fps={FPS},format=yuv420p",
                "-frames:v", "90", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", f"{T}/s9.mp4"], check=True)
segs.append((f"{T}/s9.mp4", 3.0))
# transiciones
TR = ["slideleft", "zoomin", "slideup", "circleopen", "slideright", "fadewhite"]; X = 0.3
ins = sum([["-i", s] for s, _ in segs], []); fc = ""; prev = "0:v"; t = 0
for k in range(1, len(segs)):
    t += segs[k - 1][1] - X; fc += f"[{prev}][{k}:v]xfade=transition={TR[(k-1) % len(TR)]}:duration={X}:offset={t:.2f}[x{k}];"; prev = f"x{k}"
tot = t + segs[-1][1]
mus = os.path.join(A, "..", "..", "..", "herramientas-musica", "biblioteca", "energico", "1077.mp3")
fc += f"[{len(segs)}:a]atrim=0:{tot:.2f},afade=t=out:st={tot-1.2:.2f}:d=1.2[au]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", mus, "-filter_complex", fc, "-map", f"[{prev}]", "-map", "[au]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                os.path.join(A, "video-fresno-v2.mp4")], check=True)
print(round(tot, 1))
