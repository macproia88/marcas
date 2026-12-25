"""Reel 'Dos quintas, una al lado de la otra' con el video de Juan del 25/12 (recorrido de las dos). Sin precios."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A))
FU = os.path.join(B, "alertas", "fuentes"); SRC = sys.argv[1]
MUS = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "alegre", sorted(os.listdir(os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "alegre")))[0])
VEL = 2.2
tramos = [(8.5, 14), (2, 8.5), (14, 17), (22.5, 26), (33, 56), (64, 73.8)]
W, H = 1080, 1920
fo = ImageFont.truetype(os.path.join(FU, "Poppins-Bold.ttf"), 54)
textos = [(0, 3.6, ["Dos quintas,", "una al lado de la otra 👀".replace(" 👀", "")]),
          (3.6, 8.5, ["2 piletas · 2 quinchos", "2 parrillas"]),
          (8.5, 13.5, ["Cada una con su parque", "y toda la tranquilidad"]),
          (13.5, 18.5, ["Vengan 2 familias", "o 2 grupos de amigos juntos"]),
          (18.5, 99, ["Quinta El Florido", "General Rodríguez · Escribinos!"])]
for k, (a, b, ls) in enumerate(textos):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 1300
    for t in ls:
        w = d.textlength(t, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 28, y - 10, (W + w) / 2 + 28, y + 86), radius=18, fill=(0, 0, 0, 235))
        d.text(((W - w) / 2, y), t, font=fo, fill="white"); y += 110
    im.save(f"/tmp/dq{k}.png")
fc = ""; parts = []
for i, (a, b) in enumerate(tramos):
    fc += f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{VEL},scale=1080:1920:flags=lanczos,setsar=1,fps=30[s{i}];"; parts.append(f"[s{i}]")
fc += "".join(parts) + f"concat=n={len(tramos)}:v=1:a=0,eq=saturation=1.12:contrast=1.04,unsharp=5:5:0.6[b];"
cur = "[b]"
for k, (a, b, _) in enumerate(textos):
    fc += f"{cur}[{k+1}:v]overlay=0:0:enable='between(t,{a},{b})'[o{k}];"; cur = f"[o{k}]"
dur = sum(b - a for a, b in tramos) / VEL
fc += f"{cur}format=yuv420p[vo];[{len(textos)+1}:a]afade=t=in:d=0.4,afade=t=out:st={dur-1.2}:d=1.2,volume=0.85[ao]"
cmd = ["ffmpeg", "-y", "-v", "error", "-i", SRC] + sum([["-i", f"/tmp/dq{k}.png"] for k in range(len(textos))], []) + ["-i", MUS,
       "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]", "-t", f"{dur:.2f}", "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "25", "-maxrate", "5M", "-bufsize", "10M",
       "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", os.path.join(A, "reel-dos-quintas.mp4")]
subprocess.run(cmd, check=True); print("dur", round(dur, 1))
