"""Reel 'Así es la casa por dentro' para mandar cuando piden fotos de adentro. Uso: python3 reel_casa_adentro.py"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(AQ, "casa-adentro")
QI = os.path.dirname(AQ); FU = os.path.join(QI, "alertas", "fuentes"); TMP = "/tmp/reel_casa"; os.makedirs(TMP, exist_ok=True)
MUS = os.path.join(os.path.dirname(QI), "herramientas-musica", "biblioteca", "alegre", "801.mp3")
OUT = os.path.join(QI, "videos", "reel-casa-por-dentro.mp4")
W, H, FPS = 1080, 1920, 30
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)

def cartel(lineas, y, path, chico=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, t in enumerate(lineas):
        fo = f(72 if i == 0 else 52); w = d.textlength(t, font=fo); hh = 105 if i == 0 else 80
        d.rounded_rectangle(((W - w) / 2 - 36, y, (W + w) / 2 + 36, y + hh), radius=28, fill=(255, 255, 255, 240) if i == 0 else (12, 70, 120, 235))
        d.text(((W - w) / 2, y + (12 if i == 0 else 10)), t, font=fo, fill=(15, 40, 70) if i == 0 else (255, 255, 255)); y += hh + 16
    if chico:
        fo = f(42, "Regular"); w = d.textlength(chico, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 28, y, (W + w) / 2 + 28, y + 72), radius=24, fill=(0, 0, 0, 170)); d.text(((W - w) / 2, y + 10), chico, font=fo, fill=(255, 255, 255))
    im.save(path)

def foto(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB"); s = max(W * 1.08 / im.width, H * 1.08 / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - int(W * 1.08)) // 2, (im.height - int(H * 1.08)) // 2
    im.crop((x0, y0, x0 + int(W * 1.08), y0 + int(H * 1.08))).save(dst, quality=94)

def seg_foto(src, dur, ov, out):
    j = os.path.join(TMP, os.path.basename(src) + ".jpg"); foto(src, j); n = int(dur * FPS)
    vf = f"[0:v]scale={int(W*1.08)}:{int(H*1.08)},crop={W}:{H}:'(iw-{W})/2*(1-t/{dur})':'(ih-{H})/2*(1-t/{dur})',setsar=1,fps={FPS}[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", j, "-i", ov, "-filter_complex", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", out], check=True)

def seg_pan(src, dur, ov, out, x0=0, x1=None, sentido=1, alto=1150):
    """Foto horizontal: franja de {alto}px de alto en el medio que se recorre de costado, sobre la misma foto desenfocada."""
    im = Image.open(src).convert("RGB"); x1 = x1 or im.width; im = im.crop((x0, 0, x1, im.height))
    s = alto / im.height; fr = im.resize((max(W, int(im.width * s)), alto), Image.LANCZOS)
    k = H / im.height; fondo = im.resize((max(W, int(im.width * k)), H), Image.LANCZOS)
    fondo = fondo.crop(((fondo.width - W) // 2, 0, (fondo.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(28))
    fondo = Image.eval(fondo, lambda v: int(v * 0.55))
    jf = os.path.join(TMP, os.path.basename(src) + f".{x0}.fondo.jpg"); fondo.save(jf, quality=92)
    j = os.path.join(TMP, os.path.basename(src) + f".{x0}.pan.jpg"); fr.save(j, quality=94)
    rango = fr.width - W; a, b = (0, rango) if sentido > 0 else (rango, 0); y = (H - alto) // 2 - 40
    vf = (f"[1:v]crop={W}:{alto}:'{a}+({b}-{a})*t/{dur}':0,setsar=1[f];[0:v]setsar=1[bg];[bg][f]overlay=0:{y}[c];"
          f"[c][2:v]overlay=0:0:format=auto,fps={FPS},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", jf, "-loop", "1", "-t", str(dur), "-i", j, "-i", ov,
                    "-filter_complex", vf, "-frames:v", str(int(dur * FPS)), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", out], check=True)

def seg_video(src, ini, dur, ov, out):
    vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},eq=saturation=1.12:contrast=1.04[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-t", str(dur), "-i", src, "-i", ov, "-filter_complex", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", out], check=True)

if __name__ == "__main__":
    P = lambda n: os.path.join(TMP, n)
    cartel(["Así es la casa", "por dentro 🏡".replace(" 🏡", "")], 230, P("o1.png"), "Quinta El Florido · General Rodríguez")
    cartel(["Cocina comedor"], 1500, P("o2.png"), "Cocina, horno, 2 heladeras y mesa")
    cartel(["Amplia y luminosa"], 1500, P("o3.png"), "Todo a mano para cocinar y comer")
    cartel(["La habitación"], 1500, P("o4.png"), "Camas grandes · duermen hasta 5")
    cartel(["Duermen hasta 5"], 1500, P("o4b.png"), "Camas grandes y espacio de sobra")
    cartel(["Abrís la puerta…", "y tenés tu pileta"], 230, P("o5.png"))
    cartel(["Casa con pileta propia", "Escribinos para ver fechas"], 1350, P("o6.png"), "@quintaelflorido")
    C = lambda n: os.path.join(SRC, n)
    segs = []
    seg_video(C("video-interior.mp4"), 0, 6.6, P("o1.png"), P("s1.mp4")); segs.append(P("s1.mp4"))
    seg_pan(C("cocina-frente-editada-luz.jpg"), 4.0, P("o2.png"), P("s2.mp4"), 300, 2576, 1); segs.append(P("s2.mp4"))
    seg_pan(C("comedor-editada-luz.jpg"), 3.5, P("o3.png"), P("s3.mp4"), 400, 2300, -1); segs.append(P("s3.mp4"))
    # Habitación: solo la parte de las camas (a la derecha quedaba borroso el piso donde estaba el futón). Pedido de Juan 15/12.
    seg_pan(C("habitacion-a-editada-luz.jpg"), 4.5, P("o4.png"), P("s4.mp4"), 362, 1405, 1, alto=1240); segs.append(P("s4.mp4"))
    seg_video(C("video-salida-pileta.mp4"), 0, 5.5, P("o5.png"), P("s5.mp4")); segs.append(P("s5.mp4"))
    seg_foto(C("casa-pileta.jpg"), 3.8, P("o6.png"), P("s6.mp4")); segs.append(P("s6.mp4"))
    open(P("lista.txt"), "w").write("".join(f"file '{s}'\n" for s in segs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", P("lista.txt"), "-c", "copy", P("v.mp4")], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P("v.mp4")], capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", P("v.mp4"), "-i", MUS, "-filter_complex", f"[1:a]atrim=0:{dur},afade=t=in:d=0.4,afade=t=out:st={dur-1.5}:d=1.5,volume=0.8[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT], check=True)
    print(OUT, dur)
