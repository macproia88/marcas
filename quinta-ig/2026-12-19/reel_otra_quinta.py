"""Reel único de la quinta del vecino (24 y 25/12): videos + fotos, sin marca El Florido ni precio."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A); D = os.path.join(B, "destacadas")
FU = os.path.join(B, "alertas", "fuentes"); T = "/tmp/rq"; os.makedirs(T, exist_ok=True)
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL = (255, 214, 0), (255, 112, 20), (255, 255, 255)
def lienzo(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def c(d, y, t, fo, fill):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2 + 3, y + 3), t, font=fo, fill=(0, 0, 0, 210)); d.text(((W - w) / 2, y), t, font=fo, fill=fill)
def pill(d, y, t, s, alto, fill=NAR):
    fo = f(s); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 34, y, (W + w) / 2 + 34, y + alto), radius=alto // 2, fill=fill)
    d.text(((W - w) / 2, y + (alto - s * 1.25) / 2), t, font=fo, fill=BL)
# cartel fijo
im = lienzo(); d = ImageDraw.Draw(im)
for y in range(330): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(160 * (1 - y / 330))))
for y in range(H - 260, H): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(190 * (y - (H - 260)) / 260)))
pill(d, 55, "24 Y 25 DE DICIEMBRE", 32, 56); c(d, 130, "QUINTA LIBRE", f(76), AMAR)
c(d, H - 120, "General Rodríguez · Duermen 10", f(32, "Regular"), BL)
im.save(f"{T}/fijo.png")
# tramos: (archivo, tipo, desde, dur, leyenda)
TR = [("juanada-1.mp4", "v", 29, 6, "Pileta y parque"), ("juanada-3.mp4", "v", 1, 5, "Mucho verde"),
      ("juanada-f6.jpg", "f", 0, 2.6, "Parrilla y horno de barro"), ("juanada-f2.jpg", "f", 0, 2.6, "Comedor para todos"),
      ("juanada-f3.jpg", "f", 0, 2.4, "Metegol"), ("juanada-f1.jpg", "f", 0, 2.6, "Entrepiso y cuchetas"),
      ("juanada-f4.jpg", "f", 0, 2.4, "Cocina comedor"), ("juanada-f5.jpg", "f", 0, 2.2, "Cocina equipada"),
      ("juanada-2.mp4", "v", 2, 5, "¡Escribinos!")]
partes = []
for i, (a, tipo, ss, dur, ley) in enumerate(TR):
    l = lienzo(); dl = ImageDraw.Draw(l); pill(dl, H - 205, ley, 36, 66, (0, 0, 0, 150)); l.save(f"{T}/l{i}.png")
    out = f"{T}/s{i}.mp4"; n = int(dur * FPS)
    if tipo == "v":
        src = ["-ss", str(ss), "-t", str(dur), "-i", os.path.join(D, a)]
        vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}[b]"
    else:
        src = ["-loop", "1", "-t", str(dur), "-i", os.path.join(D, a)]
        vf = (f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
              f"zoompan=z='1+0.10*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1[b]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-i", f"{T}/l{i}.png", "-i", f"{T}/fijo.png", "-filter_complex",
                    vf + ";[b][1:v]overlay[c];[c][2:v]overlay,format=yuv420p[o]", "-map", "[o]", "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    partes.append(out)
open(f"{T}/lista.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
tot = sum(t[3] for t in TR)
mus = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "alegre", "1076.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/lista.txt", "-i", mus, "-filter_complex",
                f"[1:a]atrim=0:{tot},afade=t=in:d=0.5,afade=t=out:st={tot-2}:d=2[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", os.path.join(B, "videos", "reel-quinta-vecino-24-25.mp4")], check=True)
