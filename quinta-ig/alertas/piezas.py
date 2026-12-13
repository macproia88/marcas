"""Piezas de historia para Quinta El Florido: calendario de fechas libres y alerta de calor.
Tipografía tipo Instagram (Poppins), números normales. Sin precios ni WhatsApp."""
import json, datetime, calendar, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
Q = os.path.join(RAIZ, "quinta-ig")
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuentes") + "/"
def _font(nombre, s):
    for ruta in [P + nombre, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(ruta): return ImageFont.truetype(ruta, s)
    return ImageFont.load_default()
fb = lambda s: _font("Poppins-Bold.ttf", s)
fr = lambda s: _font("Poppins-Regular.ttf", s) if os.path.exists(P + "Poppins-Regular.ttf") else _font("Poppins-Light.ttf", s)
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
W, H = 1080, 1920


def ocupados():
    cal = json.load(open(os.path.join(Q, "bot", "quinta.json")))["calendario"]
    return {(c["fecha"], c["quinta"]) for c in cal if c.get("estado") != "libre"}


def libres(quinta, desde, dias):
    oc = ocupados(); out = []
    for i in range(dias):
        d = desde + datetime.timedelta(i)
        if (d.isoformat(), quinta) not in oc: out.append(d)
    return out


def fondo(foto):
    bg = Image.open(foto).convert("RGB"); r = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1)).crop((0, 0, W, H))
    bg = ImageEnhance.Color(bg).enhance(1.3).filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(bg.convert("RGBA"), Image.new("RGBA", (W, H), (0, 0, 0, 110)))


def calendario(quinta, titulo, foto, out, hoy):
    oc = ocupados(); im = fondo(foto); d = ImageDraw.Draw(im)
    def ctext(t, y, f, fill=(255, 255, 255)): d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    ctext("QUINTA EL FLORIDO", 70, fb(44), (255, 210, 63)); ctext(titulo, 125, fb(74)); ctext("Fechas libres", 225, fr(44))
    y = 320; mes = datetime.date(hoy.year, hoy.month, 1)
    for _ in range(2):
        yy, mm = mes.year, mes.month
        d.rounded_rectangle([60, y, W - 60, y + 700], 40, fill=(255, 255, 255, 238))
        nombre = ["", "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"][mm]
        d.text((110, y + 30), f"{nombre} {yy}", font=fb(48), fill=(20, 20, 20))
        cw = (W - 200) / 7; x0 = 100
        for i, dn in enumerate("LMMJVSD"):
            d.text((x0 + i * cw + cw / 2 - d.textlength(dn, font=fb(34)) / 2, y + 105), dn, font=fb(34), fill=(120, 120, 120))
        for wi, sem in enumerate(calendar.Calendar(0).monthdatescalendar(yy, mm)):
            for di, day in enumerate(sem):
                if day.month != mm: continue
                cx = x0 + di * cw + cw / 2; cy = y + 185 + wi * 88; txt = str(day.day); f = fb(38)
                if day < hoy:
                    d.text((cx - d.textlength(txt, font=f) / 2, cy - 27), txt, font=f, fill=(205, 205, 205))
                elif (day.isoformat(), quinta) not in oc:
                    d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=(46, 170, 90))
                    d.text((cx - d.textlength(txt, font=f) / 2, cy - 27), txt, font=f, fill=(255, 255, 255))
                else:
                    d.rounded_rectangle([cx - cw / 2 + 4, cy - 38, cx + cw / 2 - 4, cy + 40], 14, fill=(225, 60, 60))
                    d.text((cx - d.textlength(txt, font=fb(30)) / 2, cy - 36), txt, font=fb(30), fill=(255, 255, 255))
                    d.text((cx - d.textlength("ALQUILADO", font=fb(15)) / 2, cy + 8), "ALQUILADO", font=fb(15), fill=(255, 255, 255))
        y += 740; mes = (mes + datetime.timedelta(32)).replace(day=1)
    d.ellipse([110, 1808, 140, 1838], fill=(46, 170, 90)); d.text((155, 1795), "Libre", font=fb(36), fill=(255, 255, 255))
    d.rounded_rectangle([300, 1808, 330, 1838], 6, fill=(225, 60, 60)); d.text((345, 1795), "Alquilado", font=fb(36), fill=(255, 255, 255))
    d.text((W - 60 - d.textlength("@quintaelflorido", font=fb(36)), 1795), "@quintaelflorido", font=fb(36), fill=(255, 210, 63))
    im.convert("RGB").save(out, quality=90); return out


def alerta(temp, dia_calor, foto, out, hoy):
    im = fondo(foto); d = ImageDraw.Draw(im)
    def ctext(t, y, f, fill=(255, 255, 255)): d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
    d.rounded_rectangle([200, 150, W - 200, 230], 40, fill=(225, 60, 60)); ctext("ALERTA DE CALOR", 160, fb(46))
    ctext(f"{round(temp)}°", 260, fb(260), (255, 210, 63))
    cuando = "hoy" if dia_calor == hoy else ("mañana" if dia_calor == hoy + datetime.timedelta(1) else f"el {DIAS[dia_calor.weekday()]} {dia_calor.day}")
    ctext(f"se vienen {cuando}", 560, fb(60)); ctext("¿Dónde te vas a refrescar?", 650, fr(46))
    y = 780
    for q, tit in [("dia", "Quinta de día"), ("casa", "Casa con pileta")]:
        ls = libres(q, hoy, 10)[:6]
        d.rounded_rectangle([70, y, W - 70, y + 330], 36, fill=(255, 255, 255, 238))
        d.text((110, y + 25), tit, font=fb(50), fill=(20, 20, 20))
        d.text((110, y + 95), "Libre:" if ls else "Sin fechas libres estos días", font=fr(36), fill=(90, 90, 90))
        x, yy = 110, y + 150
        for dd in ls:
            t = f"{DIAS[dd.weekday()]} {dd.day}"; w = d.textlength(t, font=fb(38)) + 44
            if x + w > W - 100: x, yy = 110, yy + 80
            d.rounded_rectangle([x, yy, x + w, yy + 62], 31, fill=(46, 170, 90)); d.text((x + 22, yy + 6), t, font=fb(38), fill=(255, 255, 255))
            x += w + 16
        y += 370
    ctext("Escribinos por mensaje", 1560, fb(50)); ctext("y reservá tu día de pileta", 1630, fr(44))
    ctext("@quintaelflorido", 1790, fb(44), (255, 210, 63))
    im.convert("RGB").save(out, quality=90); return out
