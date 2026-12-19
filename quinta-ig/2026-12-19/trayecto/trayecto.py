"""Video del trayecto a la quinta (de un conocido): 2x más rápido, sin audio original, con carteles de cómo llegar. Sin marca."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(A, "..", "..", "alertas", "fuentes")
def f(s, n="Bold"): return ImageFont.truetype(os.path.join(FU, f"Poppins-{n}.ttf"), s)
W, H = 720, 1280; AMAR, NAR, BL = (255, 214, 0), (255, 112, 20), (255, 255, 255)
CART = [  # (desde, hasta, línea grande, línea chica)
    (0.0, 6.5, "CÓMO LLEGAR", "Seguí el auto 🚗"),
    (6.5, 12.5, "TODO DERECHO", "por la calle de tierra"),
    (12.5, 16.5, "CRUZÁS Y SEGUÍS", "derecho"),
    (16.5, 21.0, "AL FINAL", "doblá a la IZQUIERDA"),
    (21.0, 25.5, "SEGUÍ DERECHO", "ojo con los autos"),
    (25.5, 30.0, "CASITA MARRÓN", "doblá a la DERECHA "),
    (30.0, 38.0, "TODO DERECHO", "varias cuadras"),
    (38.0, 43.5, "YA CASI...", "aguantá 😅"),
    (43.5, 47.0, "AL FONDO", "a la IZQUIERDA"),
    (47.0, 60.0, "¡LLEGASTE!", "cerco de madera oscura"),
]
def cartel(i, grande, chica):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(300): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 300))))
    fg = f(70); w = d.textlength(grande, font=fg)
    d.rounded_rectangle(((W - w) / 2 - 36, 70, (W + w) / 2 + 36, 180), radius=55, fill=NAR)
    d.text(((W - w) / 2, 80), grande, font=fg, fill=BL)
    fc = f(40); emoji = None
    t = chica.replace("🚗", "").replace("😅", "").strip()
    w = d.textlength(t, font=fc)
    d.text(((W - w) / 2 + 2, 202), t, font=fc, fill=(0, 0, 0, 200)); d.text(((W - w) / 2, 200), t, font=fc, fill=AMAR)
    p = f"/tmp/tr_c{i}.png"; im.save(p); return p
SEGS = [0, 12.5, 16.5, 21, 25.5, 30, 38, 43.5]
HABLA = [7.49, 2.33, 2.38, 3.19, 2.68, 5.02, 3.63, 4.94]
SUBS = ["Bueno, cebate un mate que arrancamos. Todo derecho por esta calle de tierra, la de los cercos de madera. Sí, derecho... no te pongas creativo.",
        "Cruzás esta calle y seguís como si nada.", "Se termina la calle: doblás a la izquierda.",
        "Ojo con los autos, que acá cada uno estaciona como le pinta.", "En la casita marrón, otra vez a la derecha.",
        "Y ahora todo derecho, varias cuadras. Relajate, poné música, saludá a los vecinos.",
        "Ya casi... aguantá las ganas de ir al baño. Todavía no... todavía no...",
        "¡Ahora sí! Al fondo, a la izquierda, el portón oscuro. ¡Llegaste! Bajá las reposeras."]
def sub(i, txt):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fo = f(28, "Regular")
    lineas, l = [], ""
    for w in txt.split():
        if d.textlength((l + " " + w).strip(), font=fo) > W - 110: lineas.append(l); l = w
        else: l = (l + " " + w).strip()
    lineas.append(l); y = H - 150 - 40 * len(lineas)
    for ln in lineas:
        w = d.textlength(ln, font=fo)
        d.rounded_rectangle(((W - w) / 2 - 12, y - 2, (W + w) / 2 + 12, y + 38), radius=8, fill=(0, 0, 0, 150))
        d.text(((W - w) / 2, y), ln, font=fo, fill=BL); y += 40
    p = f"/tmp/tr_s{i}.png"; im.save(p); return p
src = sys.argv[1]; out = sys.argv[2]
ins, fc = ["-i", src], "[0:v]setpts=0.5*PTS,scale=720:1280,setsar=1,fps=30[v0];"
prev = "v0"
for i, (a, b, g, c) in enumerate(CART):
    ins += ["-i", cartel(i, g, c)]
    fc += f"[{prev}][{i+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{i+1}];"; prev = f"v{i+1}"
n0 = len(CART) + 1
for i, t in enumerate(SUBS):
    ins += ["-i", sub(i, t)]; a = SEGS[i] + 0.4; b = SEGS[i] + HABLA[i] + 0.3
    fc += f"[{prev}][{n0+i}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[s{i}];"; prev = f"s{i}"
fc += f"[{prev}]format=yuv420p[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "21", "-movflags", "+faststart", out], check=True)
