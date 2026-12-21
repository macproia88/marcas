"""Video completo de recomendación de @quintalosfresno: videos + fotos que pasó Juan, con todo lo que tienen."""
import os, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "..", "alertas", "fuentes"); T = "/tmp/fr3"
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (0, 0, 0)
U = "/mnt/user-data/uploads/"
VID = {"afuera": (f"{T}/afuera.mp4", "crop=540:716:0:122"), "adentro": (f"{T}/adentro.mp4", "crop=360:268:0:186")}
FOTO = {  # archivo, recorte (x0,y0,x1,y1) o None
    "noche": ("da7558ad", (0, 210, 1080, 2080)), "bancos": ("b59981af", None), "quincho": ("e20c7f53", None),
    "deck": ("73ce6092", None), "solbancos": ("6c688566", None), "salon": ("2490bb9c", "cap"), "salon2": ("e4cc2b53", "cap")}
SEG = [  # (tipo, fuente, desde, dur, cinta)
    ("v", "afuera", 8.5, 2.4, None),
    ("f", "deck", 0, 1.8, "PILETA GRANDE"),
    ("v", "afuera", 16, 1.8, "SOL Y PARQUE"),
    ("f", "quincho", 0, 1.8, "QUINCHO DE PAJA"),
    ("v", "afuera", 22, 1.8, "SILLONES Y REPOSERAS"),
    ("v", "afuera", 2.5, 1.6, "DUCHA Y BAÑO AFUERA"),
    ("f", "salon", 0, 1.8, "SALÓN DE 60 m²"),
    ("v", "adentro", 10.5, 1.8, "CON TELE Y MESA PARA 14"),
    ("v", "adentro", 2.2, 1.6, "COCINA EQUIPADA"),
    ("v", "adentro", 18.5, 1.6, "PARRILLA CON LUZ"),
    ("f", "bancos", 0, 1.8, "WIFI Y AIRE"),
    ("f", "noche", 0, 2.2, "Y DE NOCHE..."),
]
def limpia_cap(p):
    im = Image.open(U + p + "-image.jpg").convert("RGB").crop((0, 512, 1080, 1592))
    a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); m = np.zeros(a.shape[:2], np.uint8)
    cv2.rectangle(m, (880, 25), (1050, 135), 255, -1); cv2.circle(m, (999, 998), 48, 255, -1)
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))
def foto(k):
    p, rec = FOTO[k]
    im = limpia_cap(p) if rec == "cap" else Image.open(U + p + "-image.jpg").convert("RGB")
    if isinstance(rec, tuple): im = im.crop(rec)
    s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.12)
def txt(d, y, t, fo, fill, sh=3):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + sh, y + sh), t, font=fo, fill=(0, 0, 0, 220)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
def cinta(t, s=50):
    fo = f(s); im = Image.new("RGBA", (W, int(s * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = d.textlength(t, font=fo)
    d.rectangle(((W - w) / 2 - 24, 0, (W + w) / 2 + 24, s * 1.55), fill=AMAR); d.text(((W - w) / 2, s * 0.08), t, font=fo, fill=NEG); return im
segs = []
for i, (tp, src, ss, dur, ley) in enumerate(SEG):
    n = int(dur * FPS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(240): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(130 * (1 - y / 240))))
    txt(d, 55, "@quintalosfresno", f(38), BL)
    if i == 0:
        d.rectangle((0, 340, W, 610), fill=(0, 0, 0, 120))
        txt(d, 360, "Hoy estuvimos en", f(46, "Regular"), BL); txt(d, 425, "LA MEJOR QUINTA", f(64), AMAR); txt(d, 510, "DE ZONA NORTE", f(64), AMAR)
    ov.save(f"{T}/o{i}.png")
    if tp == "f":
        foto(src).save(f"{T}/b{i}.png")
        ins = ["-loop", "1", "-i", f"{T}/b{i}.png"]
        base = (f"[0:v]scale={W*2}:{H*2},zoompan=z='1.0+0.10*on/{n}':x='iw/2-(iw/zoom/2)+{(-1)**i*30}*on/{n}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[z]")
    else:
        fn, cr = VID[src]; ins = ["-ss", str(ss), "-i", fn]
        if src == "adentro":  # horizontal: al centro con fondo desenfocado
            base = (f"[0:v]{cr},setpts=PTS/1.15,fps={FPS},eq=saturation=1.18:contrast=1.05,split[p][q];"
                    f"[p]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2,eq=brightness=-0.15[bg];"
                    f"[q]scale={W}:-2,unsharp=5:5:0.9[fg];[bg][fg]overlay=0:(H-h)/2-40,setsar=1[z]")
        else:
            base = (f"[0:v]{cr},setpts=PTS/1.15,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
                    f"eq=saturation=1.18:contrast=1.05,unsharp=5:5:0.7[z]")
    ins += ["-i", f"{T}/o{i}.png"]; fc = base + ";[z][1:v]overlay[a]"; last = "a"
    if ley:
        cinta(ley).save(f"{T}/c{i}.png"); ins += ["-loop", "1", "-i", f"{T}/c{i}.png"]
        fc += f";[a][2:v]overlay=x='min(0,-W+W*t/0.22)':y=1040[c]"; last = "c"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + f";[{last}]format=yuv420p[o]", "-map", "[o]",
                    "-frames:v", str(n), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19", f"{T}/s{i}.mp4"], check=True)
    segs.append((f"{T}/s{i}.mp4", dur))
fin = ImageEnhance.Brightness(foto("quincho").filter(ImageFilter.GaussianBlur(16))).enhance(0.45); d = ImageDraw.Draw(fin)
txt(d, 400, "Gracias", f(58, "Regular"), BL); txt(d, 480, "@quintalosfresno", f(64), AMAR)
txt(d, 580, "por recibirnos", f(42, "Regular"), BL); txt(d, 660, "¡SÚPER", f(80), BL); txt(d, 755, "RECOMENDABLE!", f(80), BL)
fo = f(54); t = "¡SÍGANLA!"; w = d.textlength(t, font=fo)
d.rounded_rectangle(((W - w) / 2 - 50, 900, (W + w) / 2 + 50, 1000), radius=50, fill=NAR); d.text(((W - w) / 2, 912), t, font=fo, fill=BL)
fin.save(f"{T}/fin.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{T}/fin.png", "-vf",
                f"scale={W*2}:{H*2},zoompan=z='1.08-0.08*on/90':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s={W}x{H}:fps={FPS},format=yuv420p",
                "-frames:v", "90", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19", f"{T}/s99.mp4"], check=True)
segs.append((f"{T}/s99.mp4", 3.0))
TR = ["slideleft", "zoomin", "slideup", "circleopen", "slideright", "fadewhite", "smoothleft", "radial"]; X = 0.25
ins = sum([["-i", s] for s, _ in segs], []); fc = ""; prev = "0:v"; t = 0
for k in range(1, len(segs)):
    t += segs[k - 1][1] - X; fc += f"[{prev}][{k}:v]xfade=transition={TR[(k-1) % len(TR)]}:duration={X}:offset={t:.2f}[x{k}];"; prev = f"x{k}"
tot = t + segs[-1][1]
mus = os.path.join(A, "..", "..", "..", "herramientas-musica", "biblioteca", "energico", "1077.mp3")
fc += f"[{len(segs)}:a]atrim=0:{tot:.2f},afade=t=out:st={tot-1.2:.2f}:d=1.2[au]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", mus, "-filter_complex", fc, "-map", f"[{prev}]", "-map", "[au]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", os.path.join(A, "video-fresno-v3.mp4")], check=True)
print(round(tot, 1))
