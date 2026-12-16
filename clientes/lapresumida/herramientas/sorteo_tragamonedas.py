"""Reel del sorteo: notificaciones en el celular + tragamonedas que frena en las cajas navideñas. Amarillo y verde (La Presumida)."""
import os, sys, math, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from semana import B, sans
from reel_club import logo_club
W, H, FPS = 1080, 1920, 30
VER, VER2, VERO, AMAR, CREMA, BLANCO, ROJO, MARRON = (52, 104, 44), (92, 140, 40), (28, 48, 14), (252, 206, 44), (255, 248, 226), (255, 255, 255), (200, 40, 40), (150, 92, 40)
SALIDA = os.path.join(B, "videos", "sorteo-tragamonedas.mp4")
def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def rebote(t):
    t = max(0.0, min(1.0, t)); return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2

def _fondo():
    g = Image.new("RGB", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=tuple(int(VERO[i] * (1 - k) + VER[i] * k) for i in range(3)))
    luz = Image.new("RGB", (W // 4, H // 4)); ld = ImageDraw.Draw(luz); random.seed(3)
    for _ in range(26):
        x, y, r = random.randint(0, W // 4), random.randint(0, H // 4), random.randint(10, 34)
        ld.ellipse((x - r, y - r, x + r, y + r), fill=random.choice((AMAR, (200, 230, 90), (255, 230, 140), (120, 180, 60))))
    luz = luz.filter(ImageFilter.GaussianBlur(9)).resize((W, H))
    return Image.blend(g, luz, 0.33)
FONDO = _fondo()

# ---------- símbolos (dibujados 2x y achicados) ----------
def _simbolo(tipo, s=240):
    S = s * 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if tipo == "canasta":  # caja navideña con productos asomando
        d.rounded_rectangle((268, 40, 318, 220), 14, fill=(40, 90, 40)); d.rectangle((283, 15, 303, 50), fill=AMAR)  # botella
        d.ellipse((120, 100, 250, 230), fill=(230, 180, 70)); d.ellipse((145, 92, 225, 150), fill=(140, 80, 30))  # pan dulce
        d.rectangle((330, 120, 390, 230), fill=ROJO)  # turrón
        d.polygon([(70, 170), (20, 110), (150, 150)], fill=(176, 120, 60)); d.polygon([(410, 170), (460, 110), (330, 150)], fill=(176, 120, 60))  # solapas
        d.rectangle((60, 190, 420, 430), fill=(196, 140, 70)); d.rectangle((60, 190, 420, 225), fill=(170, 112, 50))
        d.rectangle((215, 190, 265, 430), fill=ROJO); d.rectangle((60, 290, 420, 330), fill=ROJO)
        for x, y in ((120, 255), (350, 255), (120, 375), (350, 375)):
            pts = [(x + 26 * __import__("math").cos(__import__("math").radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45), y + 26 * __import__("math").sin(__import__("math").radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
            d.polygon(pts, fill=AMAR)
        d.ellipse((220, 285, 260, 335), fill=AMAR)
    elif tipo == "regalo":
        d.rectangle((90, 190, 390, 420), fill=ROJO); d.rectangle((70, 140, 410, 200), fill=(225, 60, 55))
        d.rectangle((215, 140, 265, 420), fill=AMAR)
        d.ellipse((150, 70, 240, 150), outline=AMAR, width=22); d.ellipse((240, 70, 330, 150), outline=AMAR, width=22)
    elif tipo == "estrella":
        pts = [(240 + (190 if i % 2 == 0 else 80) * math.cos(math.radians(-90 + i * 36)), 250 + (190 if i % 2 == 0 else 80) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
        d.polygon(pts, fill=AMAR, outline=(210, 150, 20)); d.line(pts + [pts[0]], fill=(210, 150, 20), width=10)
    elif tipo == "arbol":
        for k in range(3): d.polygon([(240, 50 + k * 100), (90 - k * 20, 260 + k * 90), (390 + k * 20, 260 + k * 90)], fill=(40, 130, 50))
        d.rectangle((210, 420, 270, 460), fill=MARRON)
        for x, y, c in ((200, 200, ROJO), (290, 280, AMAR), (170, 340, AMAR), (300, 380, ROJO), (240, 130, ROJO)): d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=c)
    return im.resize((s, s), Image.LANCZOS)
SIMB = {k: _simbolo(k) for k in ("canasta", "regalo", "estrella", "arbol")}
RW, RH = 270, 300  # ventana de cada rodillo
ORDEN = ["regalo", "estrella", "arbol", "canasta"] * 3
def _tira():
    t = Image.new("RGB", (RW, RH * len(ORDEN)), CREMA)
    for i, k in enumerate(ORDEN): t.paste(SIMB[k], ((RW - 240) // 2, i * RH + 30), SIMB[k])
    return t
TIRA = _tira(); TIRA_B = TIRA.filter(ImageFilter.BoxBlur(0)).resize((RW, TIRA.height)).filter(ImageFilter.GaussianBlur((0, 22))) if False else TIRA.resize((RW, TIRA.height // 8)).resize((RW, TIRA.height), Image.BILINEAR)
LARGO = TIRA.height; FINAL = RH * 3  # índice 3 = canasta

def rodillo(t, para, base):
    """gira y desacelera hasta quedar en la canasta justo a 'para' segundos; después un rebotecito."""
    if t < para:
        k = t / para; D = LARGO * 3 + base
        return (FINAL - D * (1 - k) ** 3) % LARGO, k < 0.72
    k = suave((t - para) / 0.3); return FINAL - 30 * (1 - k) * math.sin(k * 9), False

def pegar_rodillo(L, x, y, off, borroso):
    src = TIRA_B if borroso else TIRA; off = int(off) % LARGO
    doble = Image.new("RGB", (RW, RH)); parte = src.crop((0, off, RW, min(LARGO, off + RH))); doble.paste(parte, (0, 0))
    if parte.height < RH: doble.paste(src.crop((0, 0, RW, RH - parte.height)), (0, parte.height))
    L.paste(doble, (x, y))

def ctext(d, t, y, f, col, sombra=None):
    w = d.textlength(t, font=f)
    if sombra: d.text(((W - w) / 2 + 5, y + 6), t, font=f, fill=sombra)
    d.text(((W - w) / 2, y), t, font=f, fill=col)

CONF = [(random.Random(i).randint(0, W), random.Random(i + 99).uniform(-1, 0.2), random.Random(i + 7).choice((AMAR, ROJO, BLANCO, (140, 210, 80))), random.Random(i + 3).uniform(0.6, 1.4)) for i in range(140)]
def confeti(L, t):
    d = ImageDraw.Draw(L)
    for x, y0, c, v in CONF:
        y = (y0 + t * 0.55 * v) * H
        if 0 < y < H:
            xx = x + 30 * math.sin(t * 4 * v + x); a = 14 * math.cos(t * 6 * v)
            d.polygon([(xx - 10, y - a), (xx + 10, y - a), (xx + 10, y + a + 4), (xx - 10, y + a + 4)], fill=c)

# ---------- escenas ----------
NOTIS = [("Sorteo navideño confirmado", "Jueves 24 en La Presumida"), ("Se sortean 3 cajas navideñas", "¡y muchos premios más!"),
         ("Ana", "¿Vamos juntas al sorteo?"), ("Mamá", "Comprá en La Presumida y anotate")]
def noti(L, x, y, titulo, cuerpo, app=True):
    card = Image.new("RGBA", (W - 2 * x, 200), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, card.width - 1, 199), 44, fill=(255, 255, 255, 236))
    L.paste(card, (x, y), card); d = ImageDraw.Draw(L)
    if app: logo_club(L, x + 80, y + 100, 104)
    else:
        d.ellipse((x + 28, y + 48, x + 132, y + 152), fill=VER2); ini = titulo[0]; f = sans(56, "Bold"); d.text((x + 80 - d.textlength(ini, font=f) / 2, y + 62), ini, font=f, fill=BLANCO)
    d.text((x + 160, y + 30), ("LA PRESUMIDA" if app else "WHATSAPP"), font=sans(30, "SemiBold"), fill=(110, 110, 110))
    d.text((x + W - 2 * x - 120, y + 30), "ahora", font=sans(30, "Medium"), fill=(130, 130, 130))
    d.text((x + 160, y + 72), titulo, font=sans(44, "Bold"), fill=(20, 20, 20))
    d.text((x + 160, y + 128), cuerpo, font=sans(40, "Medium"), fill=(60, 60, 60))

def escena_celular(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    temb = 0
    for k in range(4):
        tk = t - (0.5 + k * 0.85)
        if 0 <= tk < 0.25: temb = 14 * math.sin(tk * 90)
    ctext(d, "jueves 24 de diciembre", 230, sans(50, "Medium"), CREMA)
    ctext(d, "09:00", 290, sans(250, "Bold"), BLANCO)
    for k, (ti, cu) in enumerate(NOTIS):
        tk = t - (0.5 + k * 0.85)
        if tk < 0: continue
        y = 700 + k * 225 - int((1 - rebote(tk / 0.35)) * 160)
        noti(L, 50 + int(temb), y, ti, cu, app=k < 2)
    if t > 4.0:
        ctext(d, "¿Te enteraste?", 1640, sans(96, "Bold"), AMAR, VERO)
    return L

def escena_maquina(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    ctext(d, "¿QUÉ TE PODÉS", 170, sans(96, "Bold"), BLANCO, VERO); ctext(d, "LLEVAR?", 280, sans(130, "Bold"), AMAR, VERO)
    x0, y0 = 60, 520
    d.rounded_rectangle((x0, y0, W - x0, y0 + 620), 60, fill=ROJO, outline=AMAR, width=14)
    for i in range(22):  # foquitos
        ang = i / 22; px = x0 + 30 + ang * (W - 2 * x0 - 60)
        on = (i + int(t * 10)) % 2 == 0
        for py in (y0 + 32, y0 + 588): d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=AMAR if on else (130, 30, 30))
    paradas = (1.6, 2.3, 3.0)
    for k in range(3):
        rx = 120 + k * (RW + 30); ry = y0 + 160
        d.rounded_rectangle((rx - 12, ry - 12, rx + RW + 12, ry + RH + 12), 20, fill=VERO)
        off, b = rodillo(t, paradas[k], k * 777)
        pegar_rodillo(L, rx, ry, off, b)
    d = ImageDraw.Draw(L)
    d.line((110, y0 + 310, W - 110, y0 + 310), fill=(255, 255, 255), width=0)
    if t > 3.4:
        k = rebote((t - 3.4) / 0.4); f = sans(int(118 * k) + 1, "Bold")
        tt = "¡3 CAJAS"; w = d.textlength(tt, font=f)
        d.rounded_rectangle((60, 1200, W - 60, 1560), 40, fill=AMAR)
        d.text(((W - w) / 2, 1225), tt, font=f, fill=VERO); tt = "NAVIDEÑAS!"; w = d.textlength(tt, font=f); d.text(((W - w) / 2, 1370), tt, font=f, fill=VERO)
        confeti(L, t - 3.4)
    if t > 4.5:
        f = sans(76, "Bold"); ctext(d, "¡y muchos premios más!", 1630, f, BLANCO if int(t * 4) % 2 else AMAR, VERO)
    if 3.4 <= t < 3.55: L = Image.blend(L, Image.new("RGB", (W, H), BLANCO), 0.6 * (1 - (t - 3.4) / 0.15))
    return L

PASOS = [("1", "Comprá en", "La Presumida"), ("2", "Dejá tus datos", "en el local"), ("3", "Vení el 24", "al sorteo")]
def escena_pasos(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    ctext(d, "¿CÓMO", 180, sans(120, "Bold"), BLANCO, VERO); ctext(d, "PARTICIPO?", 310, sans(120, "Bold"), AMAR, VERO)
    for k, (n, a, b) in enumerate(PASOS):
        tk = t - (0.4 + k * 1.1)
        if tk < 0: continue
        s = rebote(tk / 0.4); y = 560 + k * 360
        card = Image.new("RGBA", (960, 300), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, 959, 299), 40, fill=CREMA); cd.ellipse((40, 50, 240, 250), fill=VER); f = sans(140, "Bold")
        cd.text((140 - cd.textlength(n, font=f) / 2, 58), n, font=f, fill=AMAR)
        cd.text((290, 60), a, font=sans(74, "Bold"), fill=VERO); cd.text((290, 155), b, font=sans(66, "Medium"), fill=VER)
        if s != 1: card = card.resize((max(1, int(960 * s)), max(1, int(300 * s))))
        L.paste(card, ((W - card.width) // 2, y + (300 - card.height) // 2), card)
    if t > 4.0: ctext(d, "¡Tenés que estar presente!", 1680, sans(70, "Bold"), AMAR if int(t * 4) % 2 else BLANCO, VERO)
    return L

def escena_cuando(t):
    L = FONDO.copy(); d = ImageDraw.Draw(L)
    k = rebote(t / 0.4); f = sans(int(220 * k) + 1, "Bold"); ctext(d, "24/12", 230 + int((1 - k) * 40), f, AMAR, VERO)
    ctext(d, "Jueves", 170, sans(72, "SemiBold"), BLANCO)
    for j, (lugar, hora) in enumerate((("BECCAR", "9 H"), ("FLORIDA", "11 H"))):
        kk = suave((t - 0.7 - j * 0.45) / 0.4)
        if kk <= 0: continue
        y = 620 + j * 290; x = 60 + int((1 - kk) * 1000)
        d.rounded_rectangle((x, y, x + 960, y + 230), 36, fill=CREMA)
        d.text((x + 50, y + 62), lugar, font=sans(100, "Bold"), fill=VERO)
        f2 = sans(120, "Bold"); w2 = d.textlength(hora, font=f2)
        d.rounded_rectangle((x + 960 - w2 - 90, y + 25, x + 935, y + 205), 28, fill=VER); d.text((x + 960 - w2 - 57, y + 40), hora, font=f2, fill=AMAR)
    if t > 1.8:
        logo_club(L, W // 2, 1420, int(300 * suave((t - 1.8) / 0.4)) + 2)
    if t > 2.4:
        ctext(d, "Etiquetá a tu compañera", 1640, sans(64, "Bold"), BLANCO, VERO); ctext(d, "de sorteo", 1720, sans(64, "Bold"), AMAR, VERO)
    return L

ESCENAS = [(escena_celular, 5.0), (escena_maquina, 6.6), (escena_pasos, 5.6), (escena_cuando, 5.2)]

if __name__ == "__main__":
    solo = [float(x) for x in sys.argv[1:]]
    if solo:  # cuadros de prueba
        T = 0
        for f, dur in ESCENAS:
            for s in solo:
                if T <= s < T + dur: f(s - T).save(f"/tmp/trag_{s}.jpg", quality=85); print(f"/tmp/trag_{s}.jpg")
            T += dur
        sys.exit()
    tmp = tempfile.mkdtemp(); v = f"{tmp}/v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-movflags", "+faststart", v], stdin=subprocess.PIPE)
    n = 0
    for f, dur in ESCENAS:
        for i in range(int(dur * FPS)):
            pr.stdin.write(f(i / FPS).convert("RGB").tobytes()); n += 1
    pr.stdin.close(); pr.wait(); os.replace(v, SALIDA); print("ok", SALIDA, round(n / FPS, 1))
