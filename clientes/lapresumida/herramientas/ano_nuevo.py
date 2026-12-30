"""Año nuevo: reel tipo chat ("¿Cómo andás? ¿Todo bien?") + historia con el horario del 31.
Uso: python3 ano_nuevo.py            -> La Presumida
     LP_MARCA=paz python3 ano_nuevo.py -> Pastas Paz
     agregar --cuadros para ver cuadros sueltos."""
import os, sys, subprocess, tempfile, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import viral_cinco as v

PAZ = v.MARCA == "paz"
W, H, FPS = v.W, v.H, 30
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUS = os.path.join(B, "..", "..", "herramientas-musica", "biblioteca")
NOMBRE = "Pastas Paz" if PAZ else "La Presumida"
LUGAR = "Olivos · Gutiérrez 1186" if PAZ else "Florida · Beccar"
HORARIO = "de 9 a 15:30"
ORO, CARTA, TIT, TX = v.ORO_F, v.CARTA_F, v.TIT_F, v.TX
ACENTO = (210, 50, 45) if PAZ else (128, 30, 40)
sans = v.sans
FONDO = v.fondo_fiesta()
if PAZ: logo = v.logo_club
else:
    from reel_club import logo_club as logo


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def envolver(d, txt, f, maxw):
    out, ln = [], ""
    for w in txt.split():
        t = (ln + " " + w).strip()
        if d.textlength(t, font=f) > maxw and ln: out.append(ln); ln = w
        else: ln = t
    return out + [ln]


MSJ = [(0.6, "L", "Hola, ¿cómo andás?"), (1.5, "L", "¿Todo bien?"), (2.8, "R", "Sí, todo bien. ¿Por?"),
       (4.1, "L", "Te queríamos desear un muy feliz año nuevo"),
       (5.6, "L", "Gracias por elegirnos todo este año. Nos vemos en el 2027"),
       (7.2, "L", f"Ah, y mañana 31 abrimos {HORARIO}. ¡Encargá con tiempo!")]
CHAT_FIN = 9.6
FIN_DUR = 4.6


def chat(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    d.rectangle((0, 0, W, 210), fill=(18, 24, 20))
    logo(L, 110, 120, 120)
    d.text((190, 68), NOMBRE, font=sans(52, "SemiBold"), fill="white")
    d.text((190, 132), "en línea", font=sans(34, "Medium"), fill=(170, 210, 170))
    f = sans(56, "Medium"); y = 420; lh = 70
    visibles = [m for m in MSJ if t >= m[0]]
    bloques = []
    for t0, lado, txt in visibles:
        lns = envolver(d, txt, f, 760); h = len(lns) * lh + 46
        bloques.append((t0, lado, lns, h))
    alto = sum(b[3] + 26 for b in bloques)
    y = min(420, 1750 - alto)  # sube el chat cuando se llena
    for t0, lado, lns, h in bloques:
        k = suave((t - t0) / 0.25)
        tw = max(d.textlength(ln, font=f) for ln in lns) + 60
        x = 60 if lado == "L" else W - 60 - tw
        col = (255, 255, 255) if lado == "L" else (220, 248, 198)
        dy = int((1 - k) * 40)
        d.rounded_rectangle((x, y + dy, x + tw, y + dy + h), 34, fill=col)
        for i, ln in enumerate(lns): d.text((x + 30, y + dy + 20 + i * lh), ln, font=f, fill=(25, 25, 25))
        y += h + 26
    # "escribiendo..." antes de cada mensaje de la marca
    prox = [m for m in MSJ if m[0] > t and m[1] == "L"]
    if prox and prox[0][0] - t < 0.7 and t > 0.1:
        x, yy = 60, y
        d.rounded_rectangle((x, yy, x + 150, yy + 80), 34, fill=(255, 255, 255))
        for i in range(3):
            a = 0.5 + 0.5 * ((int(t * 6) + i) % 3 == 0)
            c = int(200 - 120 * a); d.ellipse((x + 32 + i * 34, yy + 30, x + 52 + i * 34, yy + 50), fill=(c, c, c))
    return L


def final(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    k = suave(t / 0.5)
    f = sans(int(150 * (0.8 + 0.2 * k)), "Bold"); tx = "¡Feliz 2027!"
    tw = d.textlength(tx, font=f); d.text(((W - tw) / 2 + 5, 236), tx, font=f, fill=(0, 0, 0)); d.text(((W - tw) / 2, 230), tx, font=f, fill=TIT)
    logo(L, W // 2, 650, 300)
    if t > 0.5:
        top = 860
        d.rounded_rectangle((90, top, W - 90, top + 760), 56, fill=CARTA, outline=ORO, width=10)
        y = top + 70
        for txt, sz, peso, col in (("Gracias por elegirnos", 58, "SemiBold", TX), ("todo este año", 58, "SemiBold", TX), ("-", 0, 0, 0),
                                    ("Mañana 31 de diciembre", 60, "Medium", TX), (HORARIO, 130, "Bold", ACENTO)):
            if txt == "-": d.line((W // 2 - 170, y + 20, W // 2 + 170, y + 20), fill=ORO, width=5); y += 60; continue
            ff = sans(sz, peso); w_ = d.textlength(txt, font=ff); d.text(((W - w_) / 2, y), txt, font=ff, fill=col); y += int(sz * 1.3)
        ff = sans(50, "SemiBold"); w_ = d.textlength(LUGAR, font=ff)
        d.rounded_rectangle(((W - w_) / 2 - 46, y + 20, (W + w_) / 2 + 46, y + 112), 46, fill=ORO)
        d.text(((W - w_) / 2, y + 36), LUGAR, font=ff, fill="white")
    return L


def historia():
    L = final(2.0)
    p = os.path.join(B, "img", ("paz-" if PAZ else "") + "ano-nuevo-historia.jpg"); L.save(p, quality=93); return p


def render():
    out = os.path.join(B, "videos", ("paz-" if PAZ else "") + "ano-nuevo.mp4"); tmp = tempfile.mkdtemp()
    total = CHAT_FIN + FIN_DUR
    musica = "pop/200.mp3" if PAZ else "alegre/1072.mp3"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", "1", "-i", os.path.join(MUS, musica), "-map", "0:v", "-map", "1:a",
                           "-af", f"afade=t=in:st=0:d=0.4,afade=t=out:st={total-1.3:.2f}:d=1.3", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart",
                           f"{tmp}/o.mp4"], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        t = i / FPS
        pr.stdin.write((chat(t) if t < CHAT_FIN else final(t - CHAT_FIN)).convert("RGB").tobytes())
    pr.stdin.close(); pr.wait(); os.replace(f"{tmp}/o.mp4", out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3.5", "-i", out, "-frames:v", "1", "-q:v", "3", out.replace(".mp4", "-portada.jpg")])
    # historia en video (15 s) con la misma música
    hv = out.replace("ano-nuevo.mp4", "ano-nuevo-historia.mp4"); hj = historia()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", hj, "-ss", "1", "-i", os.path.join(MUS, musica), "-map", "0:v", "-map", "1:a",
                    "-vf", "format=yuv420p,loop=-1:1,trim=duration=15,fade=t=in:st=0:d=0.4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-af", "afade=t=in:st=0:d=0.5,afade=t=out:st=13.6:d=1.4", "-c:a", "aac", "-b:a", "160k", "-t", "15", "-movflags", "+faststart", hv], check=True)
    u = os.path.join(MUS, "usados.json"); d = json.load(open(u)); d[musica] = time.time(); json.dump(d, open(u, "w"), indent=1)
    print("ok", out, hv, hj)


if __name__ == "__main__":
    if "--cuadros" in sys.argv:
        for t in (1.0, 3.2, 6.2, 8.6): chat(t).save(f"/tmp/an_chat_{t}.jpg", quality=80)
        final(2.0).save("/tmp/an_final.jpg", quality=80)
    else: render()
