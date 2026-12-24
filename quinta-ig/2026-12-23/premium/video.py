"""Reel premium: videos estabilizados (vidstab), color parejo, cortes lentos con fundidos, fotos mejoradas con zoom suave,
textos chicos y finos (Poppins Light), música tranquila. Sin precios."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(os.path.dirname(A)); T = "/tmp/prem"; os.makedirs(T, exist_ok=True)
O = os.path.join(B, "videos", "originales"); FU = os.path.join(B, "alertas", "fuentes")
W, H, FPS = 1080, 1920, 30
GRADE = "eq=contrast=1.06:saturation=1.18:gamma=1.03,colorbalance=rs=0.02:bs=-0.02:rh=0.03:bh=-0.03,unsharp=5:5:0.6,hqdn3d=1.5:1.5:3:3"
def f(s, n="Light"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
def texto(nombre, lineas, y0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(y0 - 120, y0 + 260): a = int(110 * max(0, 1 - abs(y - y0 - 70) / 190)); d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    y = y0
    for t, s, n, esp in lineas:
        t2 = (" " * esp).join(t) if esp else t; fo = f(s, n); w = d.textlength(t2, font=fo)
        d.text(((W - w) / 2, y), t2, font=fo, fill=(255, 255, 255, 240)); y += int(s * 1.5)
    p = f"{T}/{nombre}.png"; im.save(p); return p
def clip(nombre, src, ss, dur, horizontal=False, ov=None):
    raw = f"{T}/{nombre}_raw.mp4"; tr = f"{T}/{nombre}.trf"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur + 0.5), "-i", src, "-vf", "vidstabdetect=shakiness=6:accuracy=12:result=" + tr, "-f", "null", "-"], check=True)
    vf = f"vidstabtransform=input={tr}:smoothing=30:zoom=4,{GRADE},"
    vf += (f"crop=ih*9/16:ih,scale={W}:{H}" if horizontal else f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}") + f",setsar=1,fps={FPS}"
    ins = ["-ss", str(ss), "-t", str(dur), "-i", src]; fc = f"[0:v]{vf}[v]"; last = "v"
    if ov: ins += ["-i", ov]; fc += f";[v][1:v]overlay=0:0:enable='gte(t,0.4)'[w]"; last = "w"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + f";[{last}]format=yuv420p[o]", "-map", "[o]", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", raw], check=True); return raw, dur
def foto(nombre, fn, dur, ov=None):
    n = int(dur * FPS); ins = ["-loop", "1", "-i", os.path.join(A, fn)]
    fc = (f"[0:v]scale={W}:{int(W*1350/1080)},setsar=1[p];[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.12[bg];"
          f"[bg][p]overlay=0:(H-h)/2[c];[c]scale={W*2}:{H*2},zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[v]")
    last = "v"
    if ov: ins += ["-i", ov]; fc += ";[v][1:v]overlay[w]"; last = "w"
    out = f"{T}/{nombre}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + f";[{last}]format=yuv420p[o]", "-map", "[o]", "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], check=True); return out, dur
t0 = texto("t0", [("QUINTA EL FLORIDO", 58, "Light", 1), ("General Rodríguez", 34, "Light", 0)], 1420)
t1 = texto("t1", [("Pileta propia", 44, "Light", 0)], 1500)
t2 = texto("t2", [("Casa para dormir", 44, "Light", 0)], 1500)
t3 = texto("t3", [("Quincho y parque", 44, "Light", 0)], 1500)
tf = texto("tf", [("Tu lugar este verano", 50, "Light", 0), ("Reservá por mensaje", 34, "Light", 0)], 1420)
P = [clip("c1", os.path.join(B, "hd-recorrida.mp4"), 0.5, 4.5, True, t0),
     foto("f1", "premium-2.jpg", 3.2, t1),
     clip("c2", os.path.join(O, "dd370f8f-WhatsApp_Video_2026-11-04_at_18.54.56.mp4"), 0, 4.5, False, t2),
     foto("f2", "premium-5.jpg", 2.8), foto("f3", "premium-6.jpg", 2.8),
     foto("f4", "premium-1.jpg", 3.2, t3),
     clip("c3", os.path.join(O, "6aaaa798-WhatsApp_Video_2026-11-04_at_18.54.56_1.mp4"), 0, 4.0, False),
     foto("f5", "premium-4.jpg", 3.8, tf)]
X = 0.6; ins = sum([["-i", p] for p, _ in P], []); fc = ""; prev = "0:v"; t = 0
for k in range(1, len(P)):
    t += P[k - 1][1] - X; fc += f"[{prev}][{k}:v]xfade=transition=fade:duration={X}:offset={t:.2f}[x{k}];"; prev = f"x{k}"
tot = t + P[-1][1]
mus = os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "tranquilo", sorted(os.listdir(os.path.join(os.path.dirname(B), "herramientas-musica", "biblioteca", "tranquilo")))[0])
fc += f"[{len(P)}:a]atrim=0:{tot:.2f},afade=t=in:d=1,afade=t=out:st={tot-2:.2f}:d=2[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", mus, "-filter_complex", fc, "-map", f"[{prev}]", "-map", "[a]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", os.path.join(A, "reel-premium.mp4")], check=True)
print(round(tot, 1))
