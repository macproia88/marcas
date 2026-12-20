"""Reel 'pausalo justo': 3 s de cortes rapidísimos de la pileta; en 2 cuadros aparece un cartel oculto. La gente lo repite para pausarlo."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A)); T = "/tmp/rpz"; os.makedirs(T, exist_ok=True)
FU = os.path.join(B, "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H, FPS = 720, 1280, 30; AMAR, NAR, BL, NEG = (255, 214, 0), (255, 112, 20), (255, 255, 255), (0, 0, 0)
O = os.path.join(B, "videos", "originales")
SRC = [("hd-recorrida.mp4", B, 0.5), (O and "dd370f8f-WhatsApp_Video_2026-11-04_at_18.54.56.mp4", O, 5.5), ("hd-recorrida.mp4", B, 10.5),
       ("6aaaa798-WhatsApp_Video_2026-11-04_at_18.54.56_1.mp4", O, 1), ("f676a1a9-WhatsApp_Video_2025-12-12_at_09.27.46.mp4", O, 20),
       ("hd-recorrida.mp4", B, 0.1), ("6aaaa798-WhatsApp_Video_2026-11-04_at_18.54.56_1.mp4", O, 4.5), ("f676a1a9-WhatsApp_Video_2025-12-12_at_09.27.46.mp4", O, 3)]
# cartel fijo arriba
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 150
for t, s in (("Solo el 1% lo pausa", 54), ("justo en el cartel", 54)):
    fo = f(s); w = d.textlength(t, font=fo)
    d.rounded_rectangle(((W - w) / 2 - 18, y - 6, (W + w) / 2 + 18, y + s * 1.32), radius=14, fill=BL); d.text(((W - w) / 2, y), t, font=fo, fill=NEG); y += int(s * 1.4)
im.save(f"{T}/fijo.png")
# cartel oculto (pantalla entera)
im = Image.new("RGB", (W, H), AMAR); d = ImageDraw.Draw(im)
for t, s, y in (("¡LO PAUSASTE!", 84, 430), ("Comentá", 56, 600), ("“PILETA”", 96, 680), ("y te mandamos info 😉".replace(" 😉", ""), 44, 860)):
    fo = f(s); w = d.textlength(t, font=fo); d.text(((W - w) / 2, y), t, font=fo, fill=NEG)
im.save(f"{T}/oculto.png")
partes = []
for i, (fn, carp, ss) in enumerate(SRC):
    out = f"{T}/c{i}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", os.path.join(carp, fn), "-vf",
                    f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},eq=saturation=1.25:contrast=1.07,unsharp=5:5:0.8,format=yuv420p",
                    "-frames:v", "11", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    partes.append(out)
    if i == 5:  # cartel oculto: 2 cuadros
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{T}/oculto.png", "-vf", f"fps={FPS},format=yuv420p", "-frames:v", "2",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", f"{T}/x.mp4"], check=True); partes.append(f"{T}/x.mp4")
open(f"{T}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
mus = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "energico", "989.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/l.txt", "-i", f"{T}/fijo.png", "-i", mus, "-filter_complex",
                "[0:v][1:v]overlay=0:0:enable='lt(mod(n,90),100)'[v];[v]format=yuv420p[o]", "-map", "[o]", "-map", "2:a", "-shortest",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", os.path.join(A, "reel-pausalo.mp4")], check=True)
