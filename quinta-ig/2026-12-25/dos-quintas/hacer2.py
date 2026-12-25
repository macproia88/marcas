"""Reel 'Dos quintas' v2: más material (video 2 + 2 fotos de Juan del 25/12), cortes más rápidos y música latina de fiesta. Sin precios."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A))
FU = os.path.join(B, "alertas", "fuentes"); V1, V2 = sys.argv[1], sys.argv[2]
MUS = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "latino", "1165.mp3")
VEL = 2.3; W, H = 1080, 1920; FOTO_S = 1.6
# preparar fotos verticales 1080x1920 (un poco más grandes para el zoom)
fv = ImageOps.fit(ImageOps.exif_transpose(Image.open(os.path.join(A, "foto-vertical.jpg"))).convert("RGB"), (1188, 2112), Image.LANCZOS, centering=(0.5, 0.62))
fv.save("/tmp/fotoA.jpg", quality=95)
fh = ImageOps.exif_transpose(Image.open(os.path.join(A, "foto-horizontal.jpg"))).convert("RGB")
fh = ImageOps.fit(fh, (1188, 2112), Image.LANCZOS, centering=(0.48, 0.5)); fh.save("/tmp/fotoB.jpg", quality=95)
clips = [("v2", 14.5, 19.5), ("foto", "/tmp/fotoA.jpg"), ("v1", 8.5, 14), ("v1", 2, 8.5), ("v2", 0, 4.5),
         ("v1", 33, 56), ("foto", "/tmp/fotoB.jpg"), ("v1", 64, 73.8)]
fc = ""; parts = []; dur = 0; ins = ["-i", V1, "-i", V2]; n_in = 2
for i, c in enumerate(clips):
    if c[0] == "foto":
        ins += ["-loop", "1", "-t", str(FOTO_S), "-i", c[1]]
        fc += f"[{n_in}:v]scale=1188:2112,zoompan=z='1+0.0025*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(FOTO_S*30)}:s=1080x1920:fps=30,setsar=1,trim=duration={FOTO_S}[s{i}];"
        n_in += 1; dur += FOTO_S
    else:
        src = 0 if c[0] == "v1" else 1
        fc += f"[{src}:v]trim={c[1]}:{c[2]},setpts=(PTS-STARTPTS)/{VEL},scale=1080:1920:flags=lanczos,setsar=1,fps=30[s{i}];"
        dur += (c[2] - c[1]) / VEL
    parts.append(f"[s{i}]")
fc += "".join(parts) + f"concat=n={len(clips)}:v=1:a=0,eq=saturation=1.15:contrast=1.05,unsharp=5:5:0.6[b];"
fo = ImageFont.truetype(os.path.join(FU, "Poppins-Bold.ttf"), 54)
lineas = [["Dos quintas,", "una al lado de la otra"], ["2 piletas · 2 quinchos", "2 parrillas"],
          ["Cada una con su parque", "y toda la tranquilidad"], ["Vengan 2 familias", "o 2 grupos de amigos juntos"],
          ["Quinta El Florido", "General Rodríguez · Escribinos!"]]
paso = dur / len(lineas); cur = "[b]"; t_ins = []
for k, ls in enumerate(lineas):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 1300
    for t in ls:
        w = d.textlength(t, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 28, y - 10, (W + w) / 2 + 28, y + 86), radius=18, fill=(0, 0, 0, 235))
        d.text(((W - w) / 2, y), t, font=fo, fill="white"); y += 110
    im.save(f"/tmp/dq{k}.png"); ins += ["-i", f"/tmp/dq{k}.png"]
    a = k * paso; b = (k + 1) * paso if k < len(lineas) - 1 else 999
    fc += f"{cur}[{n_in}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[o{k}];"; cur = f"[o{k}]"; n_in += 1
ins += ["-i", MUS]
fc += f"{cur}format=yuv420p[vo];[{n_in}:a]afade=t=in:d=0.3,afade=t=out:st={dur-1.2:.2f}:d=1.2,volume=0.9[ao]"
cmd = ["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc, "-map", "[vo]", "-map", "[ao]", "-t", f"{dur:.2f}",
       "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "25", "-maxrate", "5M", "-bufsize", "10M",
       "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", os.path.join(A, "reel-dos-quintas.mp4")]
subprocess.run(cmd, check=True); print("dur", round(dur, 1))
