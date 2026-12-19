"""Historia video: otra quinta libre 24 y 25/12 en Gral. Rodríguez (sin precio). 3 tramos de 9 s + carteles Poppins."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A)
FU = os.path.join(B, "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H = 720, 1280; AMAR, NAR, BL = (255, 214, 0), (255, 112, 20), (255, 255, 255)
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for y in range(0, 430):  # sombra arriba
    d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (1 - y / 430))))
for y in range(H - 380, H):
    d.line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * (y - (H - 380)) / 380)))
def c(y, t, fo, fill):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + 3, y + 3), t, font=fo, fill=(0, 0, 0, 200)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
def pill(y, t, s, alto, pad=36):
    fo = f(s); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - pad, y, (W + w) / 2 + pad, y + alto), radius=alto // 2, fill=NAR)
    d.text(((W - w) / 2, y + (alto - s * 1.25) / 2), t, font=fo, fill=BL)
pill(60, "NAVIDAD", 34, 58)
c(135, "24 Y 25", f(110), BL)
c(265, "QUINTA LIBRE", f(62), AMAR)
c(H - 290, "Pileta, parrilla y parque", f(34, "Regular"), BL)
c(H - 245, "General Rodríguez", f(34, "Regular"), BL)
pill(H - 180, "¡HABLAME!", 50, 88, 50)
c(H - 75, "@quintaelflorido", f(28, "Regular"), BL)
ov = os.path.join(A, "juanada-cartel.png"); im.save(ov)
D = os.path.join(B, "destacadas")
tr = [("juanada-1.mp4", 1), ("juanada-2.mp4", 1), ("juanada-3.mp4", 8)]
ins, fc = [], ""
for i, (v, ss) in enumerate(tr):
    ins += ["-ss", str(ss), "-t", "9", "-i", os.path.join(D, v)]
    fc += f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30[v{i}];"
fc += "[v0][v1][v2]concat=n=3:v=1:a=0[cv];[cv][3:v]overlay=0:0,format=yuv420p[out];[4:a]atrim=0:27,afade=t=out:st=25:d=2[au]"
mus = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "alegre", "1076.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", ov, "-i", mus, "-filter_complex", fc, "-map", "[out]", "-map", "[au]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "128k", "-t", "27", "-movflags", "+faststart",
                os.path.join(B, "videos", "historia-juanada-24-25.mp4")], check=True)
