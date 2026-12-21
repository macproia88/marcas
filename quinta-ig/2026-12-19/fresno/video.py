"""Videíto de recomendación de @quintalosfresno con las 4 fotos de capturas de su IG (pedido de Juan)."""
import os, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "..", "alertas", "fuentes"); T = "/tmp/fr"; os.makedirs(T, exist_ok=True)
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL = (255, 214, 0), (255, 112, 20), (255, 255, 255)
U = "/mnt/user-data/uploads/"
FOTOS = [("6e655083", "Pileta grande"), ("9e30d5a9", "Quincho de paja"), ("bc2c6932", "Parque y sol"), ("01b7965c", "Deck y mucho verde")]
def limpia(p):
    im = Image.open(U + p + "-image.jpg").convert("RGB").crop((0, 405, 1080, 1485))
    a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); m = np.zeros(a.shape[:2], np.uint8)
    cv2.rectangle(m, (880, 25), (1050, 135), 255, -1); cv2.circle(m, (999, 1000), 48, 255, -1)
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))
def cuadro(foto):  # fondo desenfocado + foto al centro
    bg = foto.resize((H, H)).crop(((H - W) // 2, 0, (H + W) // 2, H)).filter(ImageFilter.GaussianBlur(25))
    bg = ImageEnhance.Brightness(bg).enhance(0.5); bg.paste(foto.resize((W, W)), (0, (H - W) // 2)); return bg
def txt(d, y, t, fo, fill):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + 2, y + 2), t, font=fo, fill=(0, 0, 0)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
def pill(d, y, t, s, alto, fill):
    fo = f(s); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 30, y, (W + w) / 2 + 30, y + alto), radius=alto // 2, fill=fill); d.text(((W - w) / 2, y + (alto - s * 1.25) / 2), t, font=fo, fill=BL)
partes = []
for i, (p, ley) in enumerate(FOTOS):
    fr = cuadro(limpia(p)); fr.save(f"{T}/b{i}.png")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if i == 0:
        txt(d, 90, "Hoy estuvimos en", f(42, "Regular"), BL); txt(d, 150, "LA MEJOR QUINTA", f(64), AMAR); txt(d, 228, "DE ZONA NORTE", f(64), AMAR)
    pill(d, 1060, ley, 40, 72, (0, 0, 0, 150)); ov.save(f"{T}/o{i}.png")
    dur = 3.2; n = int(dur * FPS); out = f"{T}/s{i}.mp4"
    z = "1+0.08*on/%d" % n if i % 2 == 0 else "1.08-0.08*on/%d" % n
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{T}/b{i}.png", "-i", f"{T}/o{i}.png", "-filter_complex",
                    f"[0:v]scale={W*2}:{H*2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[z];[z][1:v]overlay,format=yuv420p[o]",
                    "-map", "[o]", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    partes.append(out)
# cierre
fin = cuadro(limpia(FOTOS[0][0])).filter(ImageFilter.GaussianBlur(14)); fin = ImageEnhance.Brightness(fin).enhance(0.55); d = ImageDraw.Draw(fin)
txt(d, 470, "Gracias", f(60, "Regular"), BL); txt(d, 550, "Quinta Los Fresnos", f(66), AMAR)
txt(d, 650, "por recibirnos.", f(40, "Regular"), BL); txt(d, 705, "¡Súper recomendable!", f(46), BL)
pill(d, 820, "¡SÍGANLA!", 50, 90, NAR); fin.save(f"{T}/fin.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "3", "-i", f"{T}/fin.png", "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", f"{T}/s9.mp4"], check=True)
partes.append(f"{T}/s9.mp4")
open(f"{T}/l.txt", "w").write("".join(f"file '{x}'\n" for x in partes))
tot = 3.2 * 4 + 3
mus = os.path.join(A, "..", "..", "..", "herramientas-musica", "biblioteca", "alegre", "1063.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-i", mus, "-filter_complex",
                f"[1:a]atrim=0:{tot},afade=t=in:d=0.4,afade=t=out:st={tot-1.5}:d=1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", os.path.join(A, "video-fresno.mp4")], check=True)
