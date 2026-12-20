"""Reel 'infinito': el salto a la pileta nunca termina (va y vuelve justo antes de tocar el agua). Toma de @eltorodema grabada en la quinta."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A)); T = "/tmp/rin"; os.makedirs(T, exist_ok=True)
FU = os.path.join(B, "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H = 720, 1280
V = os.path.join(B, "colabs", "2026-01-06_eltorodema_DTL4vOmgbyh.mp4")
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 330), fill=(255, 255, 255, 255)); y = 130
for t, s in (("Pausalo justo cuando", 54), ("toca el agua", 54)):
    fo = f(s); w = d.textlength(t, font=fo); d.text(((W - w) / 2, y), t, font=fo, fill=(0, 0, 0)); y += int(s * 1.3)
im.save(f"{T}/top.png")
oc = Image.new("RGB", (W, H), (255, 214, 0)); d2 = ImageDraw.Draw(oc)
for t, s, y in (("¡LO PAUSASTE!", 84, 470), ("Comentá", 56, 620), ("“PILETA”", 96, 700), ("y te mandamos info", 44, 880)):
    fo = f(s); w = d2.textlength(t, font=fo); d2.text(((W - w) / 2, y), t, font=fo, fill=(0, 0, 0))
oc.save(f"{T}/oculto.png")
# ida (cámara lenta) + vuelta (al revés): termina en el mismo cuadro en que empieza -> loop perfecto
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "15.50", "-t", "0.56", "-i", V, "-i", f"{T}/top.png", "-loop", "1", "-t", "0.067", "-i", f"{T}/oculto.png", "-filter_complex",
                "[0:v]setpts=2.7*PTS,minterpolate=fps=30:mi_mode=blend,eq=saturation=1.2:contrast=1.06,unsharp=5:5:0.6,split[a][b];"
                "[b]reverse[r];[2:v]fps=30,format=yuv420p,setsar=1[x];[a][x][r]concat=n=3:v=1:a=0[c];[c][1:v]overlay=0:0,format=yuv420p[o]",
                "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", f"{T}/v.mp4"], check=True)
mus = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "energico", "989.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{T}/v.mp4", "-i", mus, "-map", "0:v", "-map", "1:a", "-shortest",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", os.path.join(A, "reel-infinito-pausa.mp4")], check=True)
