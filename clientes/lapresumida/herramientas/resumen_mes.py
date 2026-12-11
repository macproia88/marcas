"""Placa 'Cómo viene la cuenta - último mes' para la propuesta semanal. Lee metricas/datos.json.
Uso: python3 resumen_mes.py [hasta AAAA-MM-DD] -> propuesta/img/resumen-mes.jpg
"""
import os, sys, json, datetime as dt
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_club import BORDO as TERRA, MOSTAZA, CREMA, TX, logo_club
from semana import B, serif, sans

d = json.load(open(os.path.join(B, "metricas", "datos.json"))); D = d["dias"]
hasta = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.fromisoformat(max(D))
desde = hasta - dt.timedelta(29)
def suma(a, b):
    r = {}; x = a
    while x <= b:
        for k, v in D.get(x.isoformat(), {}).items(): r[k] = r.get(k, 0) + v
        x += dt.timedelta(1)
    return r
m = suma(desde, hasta)
sem = [(desde + dt.timedelta(7 * i), min(hasta, desde + dt.timedelta(7 * i + 6))) for i in range(5) if desde + dt.timedelta(7 * i) <= hasta]
sem = [s for s in sem if (s[1] - s[0]).days == 6]
alc = [suma(a, b).get("reach", 0) for a, b in sem]
ult = max(p["timestamp"][:10] for p in d["publicaciones"])
sin = (hasta - dt.date.fromisoformat(ult)).days + 1
fmt = lambda n: f"{n:,}".replace(",", ".")

W, H = 1080, 1350
im = Image.new("RGB", (W, H), CREMA); g = ImageDraw.Draw(im)
for x in range(0, W, 80): g.rectangle((x, 0, x + 40, 230), fill=MOSTAZA); g.rectangle((x + 40, 0, x + 80, 230), fill=(224, 186, 104))
logo_club(im, W // 2, 118, 190)
def c(t, y, f, col=TX):
    w = g.textlength(t, font=f); g.text(((W - w) / 2, y), t, font=f, fill=col)
c("Cómo viene la cuenta", 250, serif(70, 700), TERRA)
c(f"@lapresumidapastas · último mes ({desde:%d/%m} al {hasta:%d/%m})", 340, sans(30, "Medium"))
tiles = [(fmt(m.get("reach", 0)), "alcance"), (fmt(m.get("views", 0)), "visualizaciones"), (fmt(m.get("total_interactions", 0)), "interacciones"),
         (fmt(m.get("profile_views", 0)), "visitas al perfil"), (fmt(m.get("website_clicks", 0)), "clics al link"),
         (fmt(d["seguidores_hist"][max(d["seguidores_hist"])]), f"seguidores hoy ({dt.date.fromisoformat(max(d['seguidores_hist'])):%d/%m})\n+{m.get('seguidos_nuevos', 0) - m.get('dejaron_de_seguir', 0)} en el mes\n{m.get('seguidos_nuevos', 0)} entraron, {m.get('dejaron_de_seguir', 0)} se fueron")]
for i, (n, t) in enumerate(tiles):
    x, y = 60 + (i % 3) * 330, 410 + (i // 3) * 200
    g.rounded_rectangle((x, y, x + 300, y + 175), 26, fill=(255, 255, 255), outline=MOSTAZA, width=4)
    w = g.textlength(n, font=serif(68, 700)); g.text((x + 150 - w / 2, y + 18), n, font=serif(68, 700), fill=TERRA)
    for j, ln in enumerate(t.split("\n")):
        f = sans(24 if j == 0 else 18, "Medium"); w = g.textlength(ln, font=f); g.text((x + 150 - w / 2, y + (112 + j * 30 if t.count(chr(10)) < 2 else 98 + j * 24)), ln, font=f, fill=TX)
g.text((70, 830), "Alcance por semana", font=sans(30, "SemiBold"), fill=TX)
mx = max(alc) or 1
for i, (v, (a, b)) in enumerate(zip(alc, sem)):
    x = 90 + i * 240; h = int(210 * v / mx); y0 = 1110
    g.rounded_rectangle((x, y0 - h, x + 150, y0), 14, fill=TERRA)
    t = fmt(v); w = g.textlength(t, font=sans(30, "SemiBold")); g.text((x + 75 - w / 2, y0 - h - 40), t, font=sans(30, "SemiBold"), fill=TX)
    t = f"{a:%d/%m}–{b:%d/%m}"; w = g.textlength(t, font=sans(22)); g.text((x + 75 - w / 2, y0 + 10), t, font=sans(22), fill=TX)
g.rounded_rectangle((60, 1170, W - 60, 1310), 30, fill=TERRA)
c(f"{sin} días sin publicar. La gente igual entra al perfil y al link.", 1190, sans(30, "SemiBold"), CREMA)
c("Desde el viernes 11/12: un reel por día.", 1245, serif(46, 700, it=True), CREMA)
os.makedirs(os.path.join(B, "propuesta", "img"), exist_ok=True)
im.save(os.path.join(B, "propuesta", "img", "resumen-mes.jpg"), quality=92); print("ok", desde, hasta, alc, sin)
