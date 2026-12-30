"""4 reels virales de pasta (sin Navidad), letra DM Sans tipo Instagram.
Uso: python3 virales_pasta.py [nombre ...] [--cuadros]   nombres: indignan ranking pov stopmotion"""
import os, sys, math, subprocess, tempfile, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from semana import sans
from reel_club import logo_club

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUS = os.path.join(B, "..", "..", "herramientas-musica", "biblioteca")
W, H, FPS = 1080, 1920, 30
CREMA, ORO, TERRA, NEGRO, ROJO = (251, 244, 230), (212, 170, 90), (181, 83, 47), (20, 20, 20), (200, 40, 40)


def foto(rel, rot=0):
    im = ImageOps.exif_transpose(Image.open(os.path.join(B, "fotos", rel))).convert("RGB")
    if rot: im = im.rotate(rot, expand=True)
    s = max(W * 1.12 / im.width, H * 1.12 / im.height)
    return im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)


def kenburns(big, k, dirx=0.5, diry=0.5, z0=1.0, z1=1.10):
    z = z0 + (z1 - z0) * k
    cw, ch = W * 1.12 / z * (big.width / (W * 1.12)), H * 1.12 / z * (big.height / (H * 1.12))
    cw, ch = big.width / z, big.height / z
    x = (big.width - cw) * dirx; y = (big.height - ch) * diry
    return big.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.BILINEAR)


def envolver(d, txt, f, maxw):
    out = []
    for parr in txt.split("\n"):
        ln = ""
        for w in parr.split():
            t = (ln + " " + w).strip()
            if d.textlength(t, font=f) > maxw and ln: out.append(ln); ln = w
            else: ln = t
        out.append(ln)
    return out


def caja(L, txt, y, size=62, peso="Bold", fondo=(255, 255, 255), color=NEGRO, alfa=1.0, maxw=900, centro=True):
    """Texto estilo Instagram: caja redondeada blanca, letra negra."""
    if alfa <= 0: return
    d = ImageDraw.Draw(L); f = sans(size, peso)
    lns = envolver(d, txt, f, maxw); lh = int(size * 1.22); pad = int(size * 0.42)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(capa)
    for i, ln in enumerate(lns):
        tw = d.textlength(ln, font=f); x = (W - tw) / 2
        yy = y + i * (lh + 6)
        cd.rounded_rectangle((x - pad, yy - pad * 0.55, x + tw + pad, yy + lh + pad * 0.25), int(size * 0.32), fill=fondo + (int(255 * alfa),))
        cd.text((x, yy), ln, font=f, fill=color + (int(255 * alfa),))
    L.paste(capa, (0, 0), capa)
    return y + len(lns) * (lh + 6)


def titulo(L, txt, y, size=86, color=(255, 255, 255), alfa=1.0, sombra=True):
    d = ImageDraw.Draw(L); f = sans(size, "Bold")
    lns = envolver(d, txt, f, 960)
    for i, ln in enumerate(lns):
        tw = d.textlength(ln, font=f); x = (W - tw) / 2; yy = y + i * int(size * 1.15)
        if sombra:
            for dx, dy in ((4, 5), (0, 5), (4, 0)): d.text((x + dx, yy + dy), ln, font=f, fill=(0, 0, 0))
        d.text((x, yy), ln, font=f, fill=color)
    return y + len(lns) * int(size * 1.15)


def oscurecer(L, y0, y1, a=0.55):
    g = Image.new("L", (1, y1 - y0))
    for i in range(y1 - y0): g.putpixel((0, i), int(255 * a * math.sin(math.pi * i / (y1 - y0)) ** 0.6))
    g = g.resize((W, y1 - y0)); L.paste(Image.new("RGB", (W, y1 - y0), (0, 0, 0)), (0, y0), g)


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def cierre(t, frase="Rica, fresca y casera"):
    L = Image.new("RGB", (W, H), CREMA); d = ImageDraw.Draw(L)
    d.rectangle((30, 30, W - 30, H - 30), outline=ORO, width=8)
    s = 0.85 + 0.15 * suave(t / 0.4)
    logo_club(L, W // 2, 720, int(430 * s))
    f = sans(84, "Bold"); tx = "La Presumida"; d.text(((W - d.textlength(tx, font=f)) / 2, 1010), tx, font=f, fill=TERRA)
    f = sans(48, "Medium"); d.text(((W - d.textlength(frase, font=f)) / 2, 1125), frase, font=f, fill=(120, 90, 60))
    f = sans(46, "SemiBold"); tx = "Florida · Beccar"; tw = d.textlength(tx, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 44, 1230, (W + tw) / 2 + 44, 1316), 43, fill=ORO)
    d.text(((W - tw) / 2, 1246), tx, font=f, fill="white")
    return L


# ---------------- 1. Cosas que indignan a los italianos ----------------
def v_indignan():
    items = [("redes/plato-ravioles-tuco-2.jpg", "Queso rallado hasta que no se vea la pasta"),
             ("redes/pro-noquis-pan.jpg", "Pan para mojar en la salsa. Obligatorio."),
             ("full/DfFK_35j_z4.jpg", "Ñoquis el 29, con plata abajo del plato"),
             ("redes/pro-lasana-milanesa.jpg", "Lasaña… con milanesa al lado"),
             ("redes/ravioles-tricolor.jpg", "Comprar las pastas frescas el domingo a la mañana")]
    esc = []
    hook = foto("redes/plato-ravioles-tuco.jpg")
    def f_hook(t):
        L = kenburns(hook, t / 2.6, 0.5, 0.45); oscurecer(L, 250, 1000, 0.6)
        y = titulo(L, "Cosas que hacemos los argentinos con la pasta", 380, 80)
        if t > 0.5: titulo(L, "que indignan a los italianos", y + 20, 80, (255, 90, 80))
        return L
    esc.append((f_hook, 2.6))
    for n, (rel, tx) in enumerate(items, 1):
        big = foto(rel)
        def f(t, big=big, n=n, tx=tx):
            L = kenburns(big, t / 2.6, 0.5 if n % 2 else 0.4, 0.5, 1.0, 1.12)
            d = ImageDraw.Draw(L)
            r = int(95 * (0.6 + 0.4 * suave(t / 0.25))); cx, cy = W // 2, 330
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ROJO)
            f2 = sans(int(r * 1.15), "Bold"); s = str(n); d.text((cx - d.textlength(s, font=f2) / 2, cy - r * 0.72), s, font=f2, fill="white")
            if t > 0.15: caja(L, tx, 1450, 64)
            return L
        esc.append((f, 2.6))
    fin = foto("full/DdwM3KKjLVI.jpg")
    def f_fin(t):
        L = kenburns(fin, t / 2.4, 0.5, 0.5); oscurecer(L, 600, 1300, 0.65)
        titulo(L, "¿Cuál hacés vos?", 760, 96)
        if t > 0.5: caja(L, "Contanos en comentarios", 980, 58)
        return L
    esc.append((f_fin, 2.4)); esc.append((lambda t: cierre(t), 2.2))
    return esc, "latino/12.mp3"


# ---------------- 2. Ranking de pastas (tier list) ----------------
def v_ranking():
    filas = [("S", (220, 60, 60)), ("A", (240, 150, 50)), ("B", (240, 205, 70))]
    pastas = [("redes/noquis-papa.jpg", "Ñoquis", 0), ("redes/raviolon-salmon-corte.jpg", "Raviolón de salmón", 0),
              ("redes/cintas-nido.jpg", "Cintas", 1), ("redes/tortelletis.jpg", "Tortelletis", 2),
              ("full/DdwM3KKjLVI.jpg", "Lasaña", 0), ("redes/ravioles-tricolor.jpg", "Ravioles", 1)]
    th = 250
    thumbs = []
    for rel, nom, fi in pastas:
        im = ImageOps.exif_transpose(Image.open(os.path.join(B, "fotos", rel))).convert("RGB")
        s = min(im.size); im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((th, th), Image.LANCZOS)
        thumbs.append((im, nom, fi))
    y0, rh = 470, 360
    T0, step = 1.2, 1.35
    total = T0 + step * len(thumbs) + 2.6

    def f(t):
        L = Image.new("RGB", (W, H), CREMA); d = ImageDraw.Draw(L)
        f1 = sans(92, "Bold"); tx = "Ranking de pastas"; d.text(((W - d.textlength(tx, font=f1)) / 2, 150), tx, font=f1, fill=NEGRO)
        f2 = sans(52, "Medium"); tx = "¿Estás de acuerdo?"; d.text(((W - d.textlength(tx, font=f2)) / 2, 275), tx, font=f2, fill=(110, 90, 70))
        cuenta = [0, 0, 0]
        for i, (lab, col) in enumerate(filas):
            y = y0 + i * rh
            d.rounded_rectangle((40, y, 210, y + rh - 20), 22, fill=col)
            f3 = sans(130, "Bold"); d.text((125 - d.textlength(lab, font=f3) / 2, y + 90), lab, font=f3, fill="white")
            d.rounded_rectangle((225, y, W - 40, y + rh - 20), 22, fill=(238, 228, 210))
        for k, (im, nom, fi) in enumerate(thumbs):
            tk = t - (T0 + k * step)
            if tk < 0: continue
            slot = cuenta[fi]; cuenta[fi] += 1
            tx_ = 245 + slot * (th + 28); ty = y0 + fi * rh + 20
            p = suave(tk / 0.45)
            # vuela desde el centro abajo
            sx, sy = W / 2 - th / 2, 1650
            x = sx + (tx_ - sx) * p; y = sy + (ty - sy) * p
            sc = 1.6 - 0.6 * p; tt = im.resize((int(th * sc), int(th * sc)))
            L.paste(tt, (int(x - (tt.width - th) / 2), int(y - (tt.height - th) / 2)))
            if p >= 1:
                f4 = sans(30, "SemiBold"); w_ = d.textlength(nom, font=f4)
                d.rounded_rectangle((tx_ + th / 2 - w_ / 2 - 12, ty + th - 46, tx_ + th / 2 + w_ / 2 + 12, ty + th - 6), 12, fill=(255, 255, 255))
                d.text((tx_ + th / 2 - w_ / 2, ty + th - 44), nom, font=f4, fill=NEGRO)
            elif tk < 1.2:
                caja(L, nom, 1600, 66)
        if t > total - 2.4:
            caja(L, "¿Cuál cambiarías de lugar? Comentá", 1560, 60, fondo=TERRA, color=(255, 255, 255))
        return L
    return [(f, total), (lambda t: cierre(t), 2.2)], "alegre/1063.mp3"


# ---------------- 3. POV: el que lleva las pastas el domingo ----------------
def v_pov():
    esc = []
    a = foto("redes/pro-caja.jpg")
    def f1(t):
        L = kenburns(a, t / 2.8, 0.5, 0.5); oscurecer(L, 220, 800, 0.6)
        titulo(L, "POV: sos el que lleva las pastas el domingo", 330, 84)
        return L
    esc.append((f1, 2.8))
    lineas = [("full/DexUs4WiHiq.jpg", "Llegás a lo de tu suegra con la caja de La Presumida", None),
              ("full/Dd37KlojSB3.jpg", "Tu suegra:", "—¿Las hiciste vos?"),
              ("full/DdgwJ92j6rk.jpg", "Vos:", "…"),
              ("redes/plato-ravioles-tuco-3.jpg", "Silencio en la mesa.", "Solo se escuchan los tenedores"),
              ("full/Dd_plwyjZWs.jpg", "Desde ese día", "te invitan todos los domingos")]
    for rel, a1, a2 in lineas:
        big = foto(rel)
        def f(t, big=big, a1=a1, a2=a2):
            L = kenburns(big, t / 2.5, 0.5, 0.5, 1.02, 1.12)
            y = caja(L, a1, 1300, 62)
            if a2 and t > 0.7: caja(L, a2, y + 40, 62, fondo=(30, 30, 30), color=(255, 255, 255))
            return L
        esc.append((f, 2.5))
    esc.append((lambda t: cierre(t, "Las pastas del domingo"), 2.3))
    return esc, "pop/1000.mp3"


# ---------------- 4. Stop motion: del paquete al plato ----------------
def v_stopmotion():
    seq = ["IMG_2970", "IMG_2971", "IMG_2975", "IMG_2976", "IMG_2979", "IMG_2984", "IMG_3003", "IMG_2991", "IMG_2992", "IMG_2993",
           "IMG_2994", "IMG_2995", "IMG_2996", "IMG_2999", "IMG_3000", "IMG_3001", "IMG_3002", "IMG_3008", "IMG_3009", "IMG_3010", "IMG_3013", "IMG_3014"]
    fr = [foto("sesion/%s.jpg" % s, rot=90) for s in seq]
    dur_f = 0.32
    def f(t):
        i = min(len(fr) - 1, int(t / dur_f)); k = (t - i * dur_f) / dur_f
        L = kenburns(fr[i], 0.3 + 0.1 * k, 0.5, 0.5, 1.0, 1.06)
        if t < 2.6: caja(L, "Del paquete al plato", 300, 76)
        if 1.0 < t < 2.6: caja(L, "en 5 minutos", 430, 76, fondo=ROJO, color=(255, 255, 255))
        if t > len(fr) * dur_f - 2.4:
            caja(L, "Pasta fresca. Sin vueltas.", 1450, 66)
        return L
    return [(f, len(fr) * dur_f + 0.6), (lambda t: cierre(t), 2.2)], "acustico/52.mp3"


VIDEOS = {"indignan": v_indignan, "ranking": v_ranking, "pov": v_pov, "stopmotion": v_stopmotion}


def render(nombre, cuadros=False):
    esc, musica = VIDEOS[nombre]()
    if cuadros:
        T = 0
        for k, (fn, du) in enumerate(esc):
            for frac in (0.15, 0.85):
                fn(du * frac).save(f"/tmp/vp_{nombre}_{k}_{int(frac*100)}.jpg", quality=80)
        return
    total = sum(d for _, d in esc)
    out = os.path.join(B, "videos", f"pasta-{nombre}.mp4"); tmp = tempfile.mkdtemp()
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", "2", "-i", os.path.join(MUS, musica), "-map", "0:v", "-map", "1:a",
                           "-af", f"afade=t=in:st=0:d=0.4,afade=t=out:st={total-1.2:.2f}:d=1.2", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart",
                           f"{tmp}/o.mp4"], stdin=subprocess.PIPE)
    for fn, du in esc:
        for i in range(int(round(du * FPS))):
            pr.stdin.write(fn(i / FPS).convert("RGB").tobytes())
    pr.stdin.close(); pr.wait(); os.replace(f"{tmp}/o.mp4", out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", out, "-frames:v", "1", "-q:v", "3", out.replace(".mp4", "-portada.jpg")])
    u = os.path.join(MUS, "usados.json"); d = json.load(open(u)); d[musica] = time.time(); json.dump(d, open(u, "w"), indent=1)
    print("ok", out, round(total, 1))


if __name__ == "__main__":
    cu = "--cuadros" in sys.argv; ns = [a for a in sys.argv[1:] if not a.startswith("--")] or list(VIDEOS)
    for n in ns: render(n, cu)
