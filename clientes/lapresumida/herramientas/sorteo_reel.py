"""Reel del sorteo navideño, estilo distinto a los de fiestas: regalo que explota, rayos dorados, ticket con sellos, calendario.
Uso: python3 sorteo_reel.py [presumida|paz]
"""
import os, sys, math, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from semana import B, sans
W, H, FPS = 1080, 1920, 30
MARCA = (sys.argv[1] if len(sys.argv) > 1 else "presumida")
ROJO, ROJO2, ORO, ORO2, CREMA, OSC = (176, 22, 38), (110, 10, 24), (238, 190, 80), (255, 226, 140), (255, 248, 232), (60, 20, 20)
if MARCA == "paz":
    TIT = "Pastas Paz · Olivos"; HORAS = [("OLIVOS", "13 h")]; LOGO = os.path.join(B, "herramientas", "logo_paz_club.png")
    SALIDA = os.path.join(B, "videos", "sorteo-paz.mp4"); CHICA = None
else:
    TIT = "La Presumida"; HORAS = [("BECCAR", "9 h"), ("FLORIDA", "11 h")]; LOGO = None
    SALIDA = os.path.join(B, "videos", "sorteo-presumida.mp4"); CHICA = os.path.join(B, "personaje", "presumida.png")


def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def rebote(t):  # 0..1 con sobrepaso
    t = max(0.0, min(1.0, t)); return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2


# ---------- fondo: degradé rojo + rayos dorados que giran ----------
def _grad():
    g = Image.new("RGB", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=(int(ROJO[0] * (1 - k) + ROJO2[0] * k), int(ROJO[1] * (1 - k) + ROJO2[1] * k), int(ROJO[2] * (1 - k) + ROJO2[2] * k)))
    return g
GRAD = _grad()
S = 2400
RAYOS = Image.new("L", (S, S), 0); _d = ImageDraw.Draw(RAYOS)
for k in range(18):
    a0 = k * 20; _d.pieslice((0, 0, S, S), a0, a0 + 9, fill=48)
RAYOS = RAYOS.filter(ImageFilter.GaussianBlur(6))
BRILLO = Image.new("L", (W, H), 0); ImageDraw.Draw(BRILLO).ellipse((W / 2 - 520, 620 - 520, W / 2 + 520, 620 + 520), fill=120); BRILLO = BRILLO.filter(ImageFilter.GaussianBlur(140))


def fondo(t, cy=760):
    r = RAYOS.rotate(t * 12, resample=Image.BILINEAR)
    m = r.crop((S // 2 - W // 2, S // 2 - cy, S // 2 + W // 2, S // 2 - cy + H))
    L = GRAD.copy(); L.paste(Image.new("RGB", (W, H), ORO2), (0, 0), m); L.paste(Image.new("RGB", (W, H), (255, 200, 120)), (0, 0), BRILLO)
    return L


# ---------- papelitos ----------
rnd = random.Random(7)
PAPEL = [dict(x=W / 2, y=760, vx=rnd.uniform(-900, 900), vy=rnd.uniform(-1500, -300), c=rnd.choice([ORO, ORO2, CREMA, (255, 255, 255), (230, 60, 70), (90, 170, 90)]),
              s=rnd.randint(10, 22), r=rnd.uniform(0, 6), vr=rnd.uniform(-9, 9)) for _ in range(160)]


def papelitos(L, t, t0, sobre_todo=True):
    dt = t - t0
    if dt < 0: return
    d = ImageDraw.Draw(L)
    for p in PAPEL:
        x = p["x"] + p["vx"] * dt * 0.8; y = p["y"] + p["vy"] * dt + 900 * dt * dt
        if y > H + 40: continue
        a = p["r"] + p["vr"] * dt; w = p["s"] * abs(math.cos(a)) + 3; h = p["s"] * 0.6
        d.polygon([(x - w, y - h), (x + w, y - h + 4), (x + w, y + h), (x - w, y + h - 4)], fill=p["c"])


# ---------- textos ----------
def centro(d, t, y, f, col, sombra=True):
    w = d.textlength(t, font=f)
    if sombra: d.text(((W - w) / 2 + 4, y + 6), t, font=f, fill=OSC)
    d.text(((W - w) / 2, y), t, font=f, fill=col)


def titulo_escala(L, lineas, y, tam, k, col=ORO2):
    """Texto que aparece con zoom y rebote (k 0..1)."""
    s = max(0.05, rebote(k))
    lay = Image.new("RGBA", (W, int(tam * 1.25 * len(lineas)) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    yy = 10
    for l in lineas:
        f = sans(tam, "Bold"); w = d.textlength(l, font=f)
        d.text(((W - w) / 2 + 5, yy + 7), l, font=f, fill=OSC); d.text(((W - w) / 2, yy), l, font=f, fill=col); yy += int(tam * 1.18)
    lay = lay.resize((max(2, int(lay.width * s)), max(2, int(lay.height * s))), Image.LANCZOS)
    L.paste(lay, (int(W / 2 - lay.width / 2), int(y - lay.height / 2)), lay)


# ---------- regalo ----------
def regalo(L, cx, cy, t, abre):
    """Caja de regalo que se sacude; abre 0..1 levanta la tapa."""
    d = ImageDraw.Draw(L); sh = 0 if abre > 0 else 14 * math.sin(t * 40) * min(1, t)
    bx, by, bw, bh = cx - 230 + sh, cy - 120, 460, 330
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 18, fill=(250, 246, 238), outline=OSC, width=6)
    d.rectangle((bx + bw / 2 - 38, by, bx + bw / 2 + 38, by + bh), fill=ROJO)
    ly = by - 90 - abre * 520; la = -25 * abre
    tapa = Image.new("RGBA", (560, 260), (0, 0, 0, 0)); td = ImageDraw.Draw(tapa)
    td.rounded_rectangle((20, 90, 540, 190), 18, fill=(250, 246, 238), outline=OSC, width=6)
    td.rectangle((280 - 40, 90, 280 + 40, 190), fill=ROJO)
    td.ellipse((150, 10, 285, 100), fill=ROJO, outline=OSC, width=5); td.ellipse((275, 10, 410, 100), fill=ROJO, outline=OSC, width=5)
    td.ellipse((250, 55, 310, 105), fill=ROJO2, outline=OSC, width=5)
    tapa = tapa.rotate(la, resample=Image.BICUBIC, expand=True)
    L.paste(tapa, (int(cx + sh - tapa.width / 2), int(ly - 10)), tapa)


# ---------- ticket ----------
def ticket(L, y0, n_ok, t_sello):
    d = ImageDraw.Draw(L); x0, x1, y1 = 80, W - 80, y0 + 900
    d.rounded_rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), 40, fill=(80, 10, 20))
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=ORO2, outline=ORO, width=8)
    for yy in (y0 + 180,): 
        for x in range(x0 + 30, x1 - 20, 34): d.ellipse((x, yy - 6, x + 12, yy + 6), fill=ROJO)
    d.ellipse((x0 - 40, y0 + 140, x0 + 40, y0 + 220), fill=ROJO); d.ellipse((x1 - 40, y0 + 140, x1 + 40, y0 + 220), fill=ROJO)
    f = sans(70, "Bold"); t = "CÓMO PARTICIPAR"; w = d.textlength(t, font=f); d.text(((W - w) / 2, y0 + 55), t, font=f, fill=ROJO)
    pasos = [("1", "Comprá en el local"), ("2", "Completá tus datos"), ("3", "Vení el 24: hay que"), ("", "estar presente")]
    y = y0 + 240
    for k, (n, txt) in enumerate(pasos):
        if n:
            d.ellipse((x0 + 60, y + 10, x0 + 160, y + 110), fill=ROJO); fn = sans(64, "Bold"); w = d.textlength(n, font=fn); d.text((x0 + 110 - w / 2, y + 22), n, font=fn, fill=CREMA)
        d.text((x0 + 190, y + 28 if n else y - 60), txt, font=sans(54, "SemiBold"), fill=OSC)
        idx = k if k < 3 else 2
        if n and idx < n_ok:
            # sello verde con tilde
            s = rebote(min(1, t_sello[idx]))
            if s > 0.05:
                r = 46 * s; cx, cy = x1 - 70, y + 60
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(40, 140, 70), width=max(2, int(9 * s)))
                d.line((cx - 0.5 * r, cy, cx - 0.1 * r, cy + 0.4 * r, cx + 0.55 * r, cy - 0.45 * r), fill=(40, 140, 70), width=max(2, int(14 * s)), joint="curve")
        y += 170 if n else 110


# ---------- calendario ----------
def calendario(L, cx, cy, k):
    s = rebote(k); w, h = int(520 * s), int(560 * s)
    if w < 10: return
    c = Image.new("RGBA", (520, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 20, 520, 560), 36, fill=(255, 255, 255), outline=OSC, width=6)
    d.rounded_rectangle((0, 20, 520, 170), 36, fill=ROJO); d.rectangle((0, 120, 520, 170), fill=ROJO)
    for x in (130, 390): d.rounded_rectangle((x - 16, 0, x + 16, 70), 12, fill=OSC)
    f = sans(70, "Bold"); t = "DICIEMBRE"; ww = d.textlength(t, font=f); d.text(((520 - ww) / 2, 55), t, font=f, fill=CREMA)
    f = sans(300, "Bold"); t = "24"; ww = d.textlength(t, font=f); d.text(((520 - ww) / 2, 170), t, font=f, fill=ROJO)
    c = c.resize((w, h), Image.LANCZOS).rotate(-6 * (1 - suave(k)), expand=True, resample=Image.BICUBIC)
    L.paste(c, (int(cx - c.width / 2), int(cy - c.height / 2)), c)


def tarjeta_hora(L, y, lugar, hora, k):
    x = -900 + suave(k) * (900 + 90); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x + 8, y + 10, x + 908, y + 200), 50, fill=(80, 10, 20))
    d.rounded_rectangle((x, y, x + 900, y + 190), 50, fill=CREMA, outline=ORO, width=7)
    d.text((x + 60, y + 48), lugar, font=sans(84, "Bold"), fill=ROJO)
    f = sans(110, "Bold"); w = d.textlength(hora, font=f); d.text((x + 860 - w, y + 30), hora, font=f, fill=OSC)


_CH = {}


def chica(alto, flip=False):
    k = (alto, flip)
    if k not in _CH:
        b = Image.open(CHICA).convert("RGBA")
        if flip:
            caja = (308, 693, 538, 754); f = b.transpose(Image.FLIP_LEFT_RIGHT); f.paste(b.crop(caja), (b.width - caja[2], caja[1])); b = f
        _CH[k] = b.resize((int(b.width * alto / b.height), alto), Image.LANCZOS)
    return _CH[k]


def logo(L, cx, cy, d):
    if LOGO:
        lg = Image.open(LOGO).convert("RGB").resize((d, d), Image.LANCZOS); m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((2, 2, d - 3, d - 3), fill=255)
        L.paste(lg, (cx - d // 2, cy - d // 2), m)
    else:
        from reel_club import logo_club
        logo_club(L, cx, cy, d)


def globo(L, t, x, y):
    d = ImageDraw.Draw(L); f = sans(62, "Bold"); w = d.textlength(t, font=f)
    d.rounded_rectangle((x, y, x + w + 80, y + 120), 60, fill=(255, 255, 255), outline=OSC, width=5)
    d.polygon([(x + w - 10, y + 115), (x + w + 50, y + 185), (x + w - 70, y + 115)], fill=(255, 255, 255))
    d.text((x + 40, y + 22), t, font=f, fill=ROJO)


def cuadros():
    # 1) regalo que se sacude y explota (0-3.2 s)
    for i in range(int(3.2 * FPS)):
        t = i / FPS; L = fondo(t)
        logo(L, W // 2, 200, 220)
        abre = suave((t - 1.3) / 0.35)
        regalo(L, W // 2, 900, t, abre)
        if t > 1.3:
            papelitos(L, t, 1.3)
            titulo_escala(L, ["¡SORTEO", "NAVIDEÑO!"], 560, 150, (t - 1.4) / 0.5)
        else:
            d = ImageDraw.Draw(L); centro(d, "¿Qué hay adentro?", 1350, sans(72, "Bold"), CREMA)
        yield L
    # 2) anuncio (3.2-6 s): la chica entra señalando (Presumida) o el logo rebota (Paz)
    for i in range(int(2.8 * FPS)):
        t = i / FPS; L = fondo(3.2 + t); papelitos(L, 3.2 + t, 1.3)
        titulo_escala(L, ["¡SORTEO", "NAVIDEÑO!"], 380, 140, 1)
        d = ImageDraw.Draw(L); centro(d, TIT, 620, sans(64, "SemiBold"), CREMA)
        if CHICA:
            c = chica(1150); k = suave(t / 0.6); x = W + 200 - k * (W + 200 - (W / 2 + 120))
            dy = -60 * abs(math.sin(math.pi * (t - 0.6) / 0.45)) if 0.6 < t < 1.5 else 0
            L.paste(c, (int(x - c.width / 2), int(H - c.height + 80 + dy)), c)
            if t > 0.9: globo(L, "¡Participá!", 90, 860)
        else:
            k = rebote(t / 0.6); logo(L, W // 2, 1150, max(20, int(560 * k)))
            if t > 0.9: centro(d, "¡Participá!", 1520, sans(110, "Bold"), ORO2)
        yield L
    # 3) ticket con los pasos sellándose (6-12 s)
    tp = [1.0, 2.4, 3.8]
    for i in range(int(6.0 * FPS)):
        t = i / FPS; L = fondo(6 + t)
        y0 = 1920 - suave(t / 0.6) * (1920 - 420)
        n_ok = sum(1 for a in tp if t >= a); ts = [(t - a) / 0.35 for a in tp]
        ticket(L, y0, n_ok, ts)
        d = ImageDraw.Draw(L); centro(d, "¡Es muy fácil!", 230, sans(96, "Bold"), ORO2)
        yield L
    # 4) calendario 24 + horarios (12-16.5 s)
    for i in range(int(4.6 * FPS)):
        t = i / FPS; L = fondo(12 + t, cy=600)
        d = ImageDraw.Draw(L); centro(d, "SORTEO", 150, sans(110, "Bold"), ORO2)
        calendario(L, W // 2, 640, t / 0.5)
        for k, (lugar, hora) in enumerate(HORAS):
            tarjeta_hora(L, 1060 + k * 240, lugar, hora, (t - 0.8 - k * 0.45) / 0.45)
        if t > 2.2:
            centro(d, "¡Tenés que estar presente!", 1580, sans(70, "Bold"), CREMA if int(t * 4) % 2 else ORO2)
        yield L
    # 5) cierre (16.6-19.6 s)
    for i in range(int(3.0 * FPS)):
        t = i / FPS; L = fondo(16.6 + t); papelitos(L, t, 0)
        logo(L, W // 2, 700, int(460 * rebote(t / 0.5)) or 10)
        d = ImageDraw.Draw(L)
        centro(d, "Comprá, completá", 1080, sans(84, "Bold"), CREMA); centro(d, "y vení el 24", 1190, sans(84, "Bold"), CREMA)
        titulo_escala(L, ["¡Te esperamos!"], 1420, 120, (t - 0.4) / 0.5)
        yield L


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", v], stdin=subprocess.PIPE)
    n = 0
    for im in cuadros(): pr.stdin.write(im.convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-c", "copy", "-movflags", "+faststart", SALIDA + ".tmp.mp4"], check=True)
    os.rename(SALIDA + ".tmp.mp4", SALIDA); print("ok", SALIDA, round(n / FPS, 1))
