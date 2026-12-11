"""Mes 15/12/2026 – 13/01/2027 (pedido de Juan 11/12: "armá 1 mes").
Reglas: fotos de catálogo sin repetir (solo las no usadas), productos mezclados, precios de showroom de la lista de Shuli;
los productos sin precio de showroom van con "Comentá PRECIO" (el agente responde por privado y deriva al WhatsApp).
Genera las piezas y agrega a cola.json como "borrador" (se publican solo con aprobación)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import viral as v, piezas_v2 as pv, reels_wa1127 as r, loops_1206 as lp

BASE = pv.BASE; IMG = os.path.join(BASE, "img", "viral"); VID = os.path.join(BASE, "videos", "v2")
s = open(os.path.join(BASE, "catalogo", "index.html"), encoding="utf-8").read()
CAT = {x["img"][2:-4]: x for x in json.JSONDecoder().raw_decode(s[s.find('[{"n"'):])[0]}
pesos = lambda n: "$" + f"{n:,}".replace(",", ".")
DIR = "📲 WhatsApp 11 4194-3328\n📍 Showroom: Román Gómez 1893, José Ingenieros\nLunes a viernes de 11 a 18:30 · Sábados de 11 a 16"
NUM = ["1️⃣", "2️⃣", "3️⃣"]
plan = []  # (id, tipo, fecha, media, texto)


def carrusel(fecha, pref, t1, t2, items, gancho, tags, cierre=""):
    """items: (foto, nombre, detalle). Precio de showroom del catálogo si existe; si no, 'Comentá PRECIO'."""
    its = [(f, n, d, pesos(CAT[f]["pl"]) if CAT[f].get("pl") else "Comentá PRECIO") for f, n, d in items]
    arch = v.carrusel_quincho(its, pref, t1, t2)
    lineas = "\n".join(f"{NUM[k]} {n} · {p if p.startswith('$') else 'comentá PRECIO'}" for k, (_, n, _, p) in enumerate(its))
    hay_precio = any(p.startswith("$") for *_, p in its)
    texto = (f"{gancho} Comentá 1, 2 o 3 👇\n\n{lineas}\n\n" + ("Precios de showroom. " if hay_precio else "")
             + ("Comentá PRECIO y te lo mandamos por privado 📩\n\n" if not all(p.startswith("$") for *_, p in its) else "")
             + (cierre + "\n\n" if cierre else "") + DIR + "\n\n" + tags)
    plan.append((f"s{fecha[5:7]}{fecha[8:10]}-car-{pref}", "CARRUSEL", fecha, arch, texto))


def historia(fecha, foto, nombre, detalle, arriba, abajo):
    x = CAT[foto]
    out = v.historia_producto(foto, nombre, detalle, pesos(x["pl"]), pesos(x["p"]), arriba, abajo, f"{fecha[:10]}-historia-{foto[:6]}.jpg")
    plan.append((f"s{fecha[5:7]}{fecha[8:10]}-his-{foto[:6]}", "STORY", fecha, [out], ""))


def loop(fecha, video, ini, titulo, sub, texto, carpeta="wa-1127", estilo="auto"):
    r.W = os.path.join(BASE, "fotos", carpeta)
    nombre = f"{fecha[2:4]}{fecha[5:7]}{fecha[8:10]}-loop-{video[:-4]}.mp4"
    lp.loop(nombre, video, ini, 7.0, titulo, sub, estilo)
    plan.append((f"s{fecha[5:7]}{fecha[8:10]}-loop-{video[:-4]}", "REEL", fecha, [os.path.join(VID, nombre)],
                 texto + "\n\nComentá PRECIO y te lo mandamos por privado 📩\n\n" + DIR))


def placa_fiesta(fecha, nombre, t1, t2, linea, texto):
    L = pv.fondo_estudio(1080, 1350, piso=0.999).convert("RGB"); d = ImageDraw.Draw(L)
    d.text((540, 330), t1, font=v.f("InterDisplay-Black.otf", 120), fill=v.TX, anchor="ma")
    d.text((540, 470), t2, font=v.f("InterDisplay-Black.otf", 120), fill=v.TERRA, anchor="ma")
    for k, l in enumerate(linea.split("\n")):
        d.text((540, 700 + k * 64), l, font=v.f("Inter-Medium.otf", 46), fill=v.MU, anchor="ma")
    d.text((540, 980), "El Carpintero 3", font=v.f("Inter-SemiBold.otf", 52), fill=v.TX, anchor="ma")
    out = os.path.join(IMG, nombre); pv.sello(pv.firma(L)).save(out, quality=93)
    plan.append((f"s{fecha[5:7]}{fecha[8:10]}-fiesta", "POST", fecha, [out], texto + "\n\n" + DIR))


T_COC = "#Cocina #BajoMesada #Alacena #MueblesDePino #JoséIngenieros #ElCarpintero3"
T_LIV = "#Living #Sillones #MueblesDeMadera #Deco #JoséIngenieros #ElCarpintero3"
T_DOR = "#Dormitorio #Ropero #MueblesDePino #Deco #JoséIngenieros #ElCarpintero3"

carrusel("2026-12-15 19:00", "1215-cocinas", "¿Cuántos metros", "tiene tu cocina?",
         [("980dae0042d3", "Combo 2,00 m", "Bajo mesada + alacena · pino macizo"),
          ("b99d26a361d1", "Combo 1,80 m", "Bajo mesada + alacena · pino macizo"),
          ("c659b3b8b74a", "Combo 1,60 m", "Bajo mesada + alacena · pino macizo")],
         "¿CUÁNTOS METROS TIENE TU COCINA? 📏", T_COC)
loop("2026-12-16 19:00", "v4.mp4", 1.0, "¿CUÁNTO ENTRA\nACÁ ADENTRO?", "Ropero de pino macizo",
     "¿Cuánto entra acá adentro? 👀 Ropero placard de pino macizo, con alzada y cajonera, hecho en nuestro taller.")
carrusel("2026-12-17 19:00", "1217-sillon-colores", "¿De qué color", "lo elegís?",
         [("f104bf2667ad", "Sillón YPF · azul", "Madera maciza · almohadón incluido"),
          ("d35963db5968", "Sillón YPF · mostaza", "Madera maciza · almohadón incluido"),
          ("010614cdf5a4", "Sillón YPF · gris claro", "Madera maciza · almohadón incluido")],
         "¿DE QUÉ COLOR LO ELEGÍS? 🎨", T_LIV)
historia("2026-12-18 11:00", "66ab7e66f4da", "Mesa Restoration 2,00 x 1,00", "Pino · estilo francés · doble base", "PARA LAS FIESTAS", "Para 8 personas")
loop("2026-12-18 19:00", "v1.mp4", 0.3, "ASÍ SALEN\nDE FÁBRICA", "Bajo mesadas listos para entregar",
     "Así salen de nuestra fábrica 🪵 Bajo mesadas de pino macizo, listos para entregar.")
historia("2026-12-19 11:00", "9f2043f5b9b0", "Ropero Restoration 80 cm", "Pino macizo · estilo francés", "SÁBADO ABIERTO 11 A 16", "Vení a verlo al showroom")
carrusel("2026-12-19 13:00", "1219-roperos", "¿Cuánto entra", "en tu placard?",
         [("c131050674dd", "Ropero 1,60 m", "Pino macizo · puertas y cajones"),
          ("91828c90be39", "Ropero 2,00 m", "Pino macizo · puertas y cajones"),
          ("48d233a3abc1", "Ropero 1,60 m con alzada", "Pino macizo · hasta el techo")],
         "¿CUÁNTO ENTRA EN TU PLACARD? 🧺", T_DOR)
carrusel("2026-12-20 13:00", "1220-banquetas", "¿Para la isla", "o la mesa?",
         [("960db041c3ad", "Banquetas tejidas x 2", "Petiribí · asiento tejido"),
          ("5cb7250724d4", "Banqueta tapizada", "Paraíso · asiento acolchado"),
          ("cf3f713ba625", "Sillas de paraíso x 2", "Asiento tapizado")],
         "¿PARA LA ISLA O PARA LA MESA? 🪑", "#Banquetas #Sillas #Cocina #MueblesDeMadera #JoséIngenieros #ElCarpintero3")
loop("2026-12-21 19:00", "v7.mp4", 0.0, "¿PARA EL CUARTO\nDE LOS CHICOS?", "Cama de pino macizo · reforzada",
     "¿Para el cuarto de los chicos? 🛏️ Cama de pino macizo de 1 plaza, reforzada.")
historia("2026-12-22 11:00", "0eff20b6549b", "Combo cocina 1,20 m", "Bajo mesada + alacena · pino", "LO MÁS PEDIDO", "Listo para llevar")
carrusel("2026-12-22 19:00", "1222-chicos", "El cuarto", "de los chicos",
         [("6c54a382d700", "Cama superpuesta", "Pino macizo · con escalera"),
          ("e931901ea0ef", "Cómoda 3 + 2 cajones", "Pino macizo"),
          ("fc18a3e49a67", "Mesa de luz", "Cajón y puerta · pino")],
         "EL CUARTO DE LOS CHICOS 🧸", "#CuartoInfantil #CamaSuperpuesta #MueblesDePino #JoséIngenieros #ElCarpintero3")
carrusel("2026-12-23 19:00", "1223-living", "Un regalo", "que dura años",
         [("aee897d372b6", "Sillón de petiribí", "Con brazos · almohadón incluido"),
          ("42c8e260b9a7", "2 sillones + mesa ratona", "Juego YPF de paraíso"),
          ("69ed63c12c66", "Sillón YPF · terracota", "Madera maciza")],
         "¿Y SI ESTA NAVIDAD REGALÁS ALGO QUE DURE AÑOS? 🎁", T_LIV,
         "Consultá por WhatsApp los horarios de las Fiestas.")
placa_fiesta("2026-12-24 11:00", "1224-navidad.jpg", "¡Feliz", "Navidad!", "Gracias por elegirnos este año.\nQue la mesa esté llena.",
             "¡Feliz Navidad! 🎄 Gracias a todos los que este año eligieron muebles de madera maciza hechos en nuestro taller. Que la mesa esté llena y la familia, cerca.\n\nConsultá por WhatsApp los horarios de las Fiestas.")
historia("2026-12-26 11:00", "35da9dcf3799", "Alacena sobre spar", "Pino macizo · ordena sin perder espacio", "PARA LA COCINA", "La más económica")
loop("2026-12-26 13:00", "v3.mp4", 0.5, "¿CON BOTONES\nO LISO?", "Respaldo tapizado · 1 y 2 plazas",
     "¿Con botones o liso? 🛏️ Respaldos tapizados para sommier, de 1 y 2 plazas.", estilo="tranquilo")
carrusel("2026-12-27 13:00", "1227-mesada", "Cocina completa", "con mesada",
         [("45ee27cdb42a", "Combo 1,00 m con mesada", "Bajo + alacena + mesada con bacha"),
          ("92228e0b049f", "Combo 1,20 m con mesada", "Bajo + alacena + mesada con bacha"),
          ("2b06040726d7", "Combo 1,40 m con mesada", "Bajo + alacena + mesada con bacha")],
         "COCINA COMPLETA CON MESADA Y BACHA 🚰", T_COC)
carrusel("2026-12-28 19:00", "1228-alacenas", "Ordená", "tu cocina",
         [("000b820bc7e4", "Alacena 1,00 m", "Pino macizo · 3 puertas"),
          ("723110675bd4", "Alacena 1,20 m", "Pino macizo · 3 puertas"),
          ("2764fd9ea1a7", "Alacena porta microondas", "Pino macizo · con estante")],
         "ORDENÁ TU COCINA ANTES DE QUE TERMINE EL AÑO ✨", T_COC)
loop("2026-12-29 19:00", "v5.mp4", 1.0, "¿CUÁNTAS\nNECESITÁS?", "Banquetas listas para entregar",
     "¿Cuántas necesitás? 🪑 Banquetas embaladas una por una, listas para entregar.")
historia("2026-12-30 11:00", "2e6a5d29eac0", "Cama superpuesta", "Pino macizo · 2 camas en 1", "PARA LOS CHICOS", "Ahorra espacio")
carrusel("2026-12-30 19:00", "1230-bajos", "¿Bajo mesada", "o combo?",
         [("98b067ce8664", "Bajo mesada 1,20 m", "Pino macizo · puertas y cajones"),
          ("601ecb1d6d87", "Combo 1,20 m", "Bajo mesada + alacena"),
          ("cfeb9bfd4313", "Bajo 1,20 m + mesada", "Con bacha incluida")],
         "¿BAJO MESADA SOLO O COMBO? 🤔", T_COC)
placa_fiesta("2026-12-31 11:00", "1231-anio-nuevo.jpg", "¡Feliz", "2027!", "Gracias por acompañarnos.\nNos vemos en el showroom.",
             "¡Feliz 2027! 🥂 Gracias por acompañarnos este año. Que el que viene traiga casa nueva, cambios lindos y muchos muebles que duren.\n\nConsultá por WhatsApp los horarios de las Fiestas.")
loop("2027-01-02 19:00", "v2.mp4", 0.0, "DIRECTO\nDE FÁBRICA", "Sin intermediarios",
     "Directo de fábrica 🚚 Muebles de madera maciza hechos en nuestro taller, sin intermediarios.")
historia("2027-01-03 11:00", "78d0f1490b01", "Alacena 80 cm", "Pino macizo · 2 puertas", "SÁBADO ABIERTO 11 A 16", "Para cocinas chicas")
carrusel("2027-01-03 13:00", "0103-renovar", "Renová la cocina", "en enero",
         [("b7a90ea5770c", "Bajo 1,60 m + mesada", "Con bacha · pino macizo"),
          ("7fd2f9a41c41", "Combo 1,40 m con mesada", "Bajo + alacena + mesada"),
          ("2f2355cbb2c1", "Combo 1,20 m", "Bajo mesada + alacena")],
         "AÑO NUEVO, COCINA NUEVA 🍳", T_COC)
carrusel("2027-01-05 19:00", "0105-sillon", "¿Cuál va", "en tu living?",
         [("1b7f3d74b437", "Sillón YPF · topo", "Madera maciza · almohadón incluido"),
          ("509469e4c177", "Sillón YPF · negro", "Madera maciza · almohadón incluido"),
          ("b1e4c966f422", "2 sillones + mesa ratona", "Juego YPF de paraíso")],
         "¿CUÁL VA EN TU LIVING? 🛋️", T_LIV)
loop("2027-01-06 19:00", "v6.mp4", 6.0, "¿ARMAMOS\nTU COCINA?", "Bajo mesada + alacena con vidrio",
     "¿Armamos tu cocina? 🍳 Bajo mesada + alacena con vidrio, de pino macizo.")
carrusel("2027-01-08 19:00", "0108-living", "Ordená", "el living",
         [("" + [k for k, x in CAT.items() if x["n"].startswith("Bahiut Vajillero de Pino")][0], "Bahiut vajillero", "Pino macizo · puertas y cajones"),
          ([k for k, x in CAT.items() if x["n"].startswith("Mesa Rack Tv Led Lcd Pin")][0], "Rack para TV", "Pino macizo · con estantes"),
          ([k for k, x in CAT.items() if x["n"].startswith("Mesa Ratona Pino Retro A")][0], "Mesa ratona retro", "Pino macizo · patas inclinadas")],
         "ORDENÁ EL LIVING 📺", T_LIV)
carrusel("2027-01-10 13:00", "0110-patio", "Para el patio", "y la galería",
         [([k for k, x in CAT.items() if x["n"].startswith("Banco con Respaldo de Pi")][0], "Banco con respaldo", "Pino macizo"),
          ([k for k, x in CAT.items() if x["n"].startswith("Baul de Pino 100x40x45")][0], "Baúl de pino", "Guarda todo · 1,00 m"),
          ([k for k, x in CAT.items() if x["n"].startswith("Mesa Bar de Pino Comedor")][0], "Mesa bar", "Pino macizo")],
         "PARA EL PATIO Y LA GALERÍA ☀️", "#Verano #Patio #Galería #MueblesDePino #JoséIngenieros #ElCarpintero3")
carrusel("2027-01-13 19:00", "0113-dormitorio", "Renová", "el dormitorio",
         [([k for k, x in CAT.items() if x["n"].startswith("Ropero Chifonier Cajoner")][0], "Chifonier", "Pino macizo · puertas y cajones"),
          ([k for k, x in CAT.items() if x["n"].startswith("Comoda Vintage Retro Mad")][0], "Cómoda vintage", "Cajones + puerta · pino"),
          ([k for k, x in CAT.items() if x["n"].startswith("Mesa de Luz de Pino con")][0], "Mesa de luz", "Pino macizo · cajón y estante")],
         "RENOVÁ EL DORMITORIO 🛏️", T_DOR)

p = os.path.join(BASE, "cola.json"); cola = json.load(open(p, encoding="utf-8")); ids = {x["id"] for x in cola}
rel = lambda a: os.path.relpath(a, os.path.join(BASE, "..", ".."))
n = 0
for i, t, fch, med, tx in plan:
    if i in ids:
        continue
    cola.append({"id": i, "tipo": t, "fecha": fch, "media": [rel(m) for m in med], "texto": tx, "estado": "borrador", "aprobado": ""}); n += 1
json.dump(cola, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("agregadas", n, "de", len(plan))
