"""Arma la propuesta semanal de La Presumida: cola.json (estado "propuesta", el robot NO la publica)
y la página propuesta/index.html para que Juan la apruebe.
Cuando Juan aprueba: pasar cada item a estado "pendiente" y completar "aprobado".
"""
import json, os, sys, re, datetime, html
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(B))
sys.path.insert(0, os.path.join(RAIZ, "tablero-auto"))
import nav as NAV

HT = "\n\n#LaPresumida #PastasFrescas #PastasCaseras #Florida #Beccar #ZonaNorte"
CLUB = "\n\nSumate al Club La Presumida: link en la bio."
SEMANA = [
 ("vie", "Viernes 11/12", "2026-12-11 19:30", "viral-hambre", "Humor de chat: \"hay frutas en la heladera\". Viernes a la noche, hora de antojo.",
  "Nunca más \"hay frutas en la heladera\" 😅\n\nPasta fresca, lista para llevar." + CLUB + HT),
 ("vie-club", "Viernes 11/12", "2026-12-11 13:48", "tutorial-club-v1", "PUBLICADO en historias. Paso a paso para registrarse en el Club.",
  "¿Cómo te sumás al Club La Presumida? 👇\n\n1. Entrá al link de nuestra bio\n2. Tocá \"La Presumida Club\"\n3. Registrate con tus datos\n4. Activá tu cupón de bienvenida\n5. En el local, decí tu DNI ¡y a disfrutar!" + HT),
 ("sab", "Sábado 12/12", "2026-12-12 12:30", "viral-etiqueta", "Formato de @rodriguezgalati (45 mil likes): busca que etiqueten amigos.",
  "Etiquetá a ese amigo que siempre dice \"un plato nomás\" 😅👇" + CLUB + HT),
 ("sab-navidad", "Sábado 12/12", "2026-12-12 19:30", "viral-navidad", "Arranca el fin de semana fuerte de encargos para Navidad.",
  "Ya podés encargar tu mesa de Navidad 🎄\n\nMatambre, vitel toné, ensalada rusa, arrollado y las pastas para el 24 y el 25.\nEncargá con tiempo, en el local o por WhatsApp." + CLUB + HT),
 ("dom", "Domingo 13/12", "2026-12-13 11:30", "viral-buendia", "Domingo de pasta. Copia el \"¿Buen día? Pasta.\" y pide compartirlo.",
  "¿Buen día? Pasta.\n¿Mal día? Pasta.\n¿Domingo? Obvio, pasta. 🍝\n\nMandáselo a tu compañera de pasta." + CLUB + HT),
 ("lun", "Lunes 14/12", "2026-12-14 19:30", "viral-pedido", "Arranca la semana de pedidos para las fiestas. Copia a @rogeliopastas (399 mil likes).",
  "Cuando la clienta del pedido grande nos escribe el 23 de diciembre 😂\n\nEncargá con tiempo tus pastas para Navidad y Año Nuevo. Pedidos en el local o por WhatsApp." + HT),
 ("mar", "Martes 15/12", "2026-12-15 19:30", "viral-tips", "Contenido útil: la gente lo guarda y lo comparte.",
  "3 errores al cocinar ravioles (y cómo evitarlos) 🍝\n\nGuardalo para el domingo." + CLUB + HT),
 ("mie", "Miércoles 16/12", "2026-12-16 19:30", "viral-elegi", "Juego de \"elegí uno\": suma comentarios, lo que más empuja el algoritmo.",
  "Solo podés elegir UNO 👀\n\nComentá tus 5 respuestas, ej: A-B-A-A-B 👇" + HT),
 ("jue", "Jueves 17/12", "2026-12-17 19:30", "fiestas-nadie", "Fiestas: nadie quiere cocinar con calor. Empuja los pedidos.",
  "Nadie quiere cocinar el 24 con 35° 🥵\n\nPor eso existe La Presumida. Encargá tus pastas para las fiestas." + CLUB + HT),
]


def main():
    SEMANA.sort(key=lambda x: x[2])
    cola = [{"id": ("s1-vie-club-historia" if d == "vie-club" else f"s1-{d}-{v}"), "tipo": ("STORY" if d == "vie-club" else "REEL"), "fecha": f, "media": [f"clientes/lapresumida/videos/{v}.mp4"],
             "texto": t, "estado": "propuesta", "aprobado": ""} for d, _, f, v, _, t in SEMANA]
    p = os.path.join(B, "cola.json")
    viejo = json.load(open(p)) if os.path.exists(p) else []
    previo = {x["id"]: x for x in viejo}
    for c in cola:  # lo ya aprobado o publicado no se pisa
        if c["id"] in previo and previo[c["id"]].get("estado") != "propuesta": c.update(estado=previo[c["id"]]["estado"], aprobado=previo[c["id"]].get("aprobado", ""), fecha=previo[c["id"]]["fecha"])
    viejo = [x for x in viejo if x["id"] != "s1-vie-club-tutorial-club-v1" and not x["id"].endswith("duelo-pasteros")]
    ids = {c["id"] for c in cola}
    json.dump([x for x in viejo if x["id"] not in ids] + cola, open(p, "w"), ensure_ascii=False, indent=1)

    ahora = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M")
    dias = ""
    for d, nom, f, v, obj, t in SEMANA:
        dias += f"""<div class="dia"><div class="dia-top"><h3>{nom}</h3><span class="tag">{"Historia · publicada" if "club" in d else "Reel · " + f[-5:] + " hs"}</span><span class="obj">{html.escape(obj)}</span></div>
<div class="piezas"><video src="../videos/{v}.mp4" poster="../videos/{v}-portada.jpg" controls playsinline preload="none"></video>
<div class="texto">{html.escape(t)}</div></div></div>\n"""
    links = []
    for href, nombre in NAV.PAGINAS:
        url = href if href.startswith("http") else NAV.BASE + href
        links.append(f'<a href="{url}">{nombre}</a>')
    links.insert(0, "<b>Propuesta Instagram</b>")
    pag = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>La Presumida · Propuesta de la semana</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,600&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{--crema:#FAF3E6;--mostaza:#E9C67A;--mostaza2:#E0BA68;--terra:#A0552A;--tx:#4A3428;--mu:#7D6860}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--crema);color:var(--tx);font-family:Inter,system-ui,sans-serif;line-height:1.5}}
header{{background:repeating-linear-gradient(90deg,var(--mostaza) 0 40px,var(--mostaza2) 40px 80px);padding:40px 20px 80px;text-align:center}}
header .card{{background:var(--crema);display:inline-block;padding:22px 34px;border-radius:24px;max-width:640px}}
header img{{width:96px}}h1{{font-family:'Cormorant Garamond',serif;font-size:42px;margin:6px 0;color:var(--terra)}}header p{{margin:0}}
.upd{{font-size:13px;color:var(--mu);margin-top:6px}}
.wrap{{max-width:1000px;margin:-40px auto 0;padding:0 16px}}
.aviso{{background:#fff;border:2px solid var(--mostaza2);border-radius:16px;padding:16px 18px}}
.dia{{background:#fff;border-radius:20px;padding:18px;margin:16px 0;box-shadow:0 6px 20px rgba(160,85,42,.08)}}
.dia-top{{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px;margin-bottom:10px}}
.dia-top h3{{font-family:'Cormorant Garamond',serif;font-size:28px;margin:0;color:var(--terra)}}
.tag{{font-size:12px;font-weight:600;background:var(--mostaza);padding:4px 10px;border-radius:20px}}img{{max-width:100%}}.obj{{font-size:14px;color:var(--mu);width:100%}}
.piezas{{display:flex;gap:14px;flex-wrap:wrap}}video{{height:420px;border-radius:12px;background:#000}}
.texto{{flex:1;min-width:240px;white-space:pre-line;background:var(--crema);border-left:3px solid var(--mostaza2);padding:12px 14px;border-radius:8px;font-size:14px}}
footer{{text-align:center;font-size:13px;color:var(--mu);padding:30px 16px 50px}}footer a{{color:var(--terra);margin:0 6px;white-space:nowrap}}
@media(max-width:600px){{video{{height:360px;width:100%;object-fit:contain}}}}
</style></head><body>
<header><div class="card"><img src="../marca/logo-club.png" alt="La Presumida"><h1>Propuesta de la semana</h1>
<p>@lapresumidapastas · viernes 11/12 al jueves 17/12 · 8 reels + la historia del Club</p><div class="upd">Última actualización: {ahora}</div></div></header>
<div class="wrap"><div class="aviso"><b>Nada se publica hasta que Juan lo apruebe.</b> Cada reel sale con su propia música, original y distinta (el robot no puede poner música de Instagram). Horarios elegidos según cuándo está conectada la audiencia (tarde-noche) y almuerzo de fin de semana.</div>
<div class="dia"><div class="dia-top"><h3>Cómo viene la cuenta</h3><span class="tag">Último mes</span></div>
<img src="img/resumen-mes.jpg" alt="Indicadores del último mes" style="width:100%;max-width:540px;border-radius:12px;display:block;margin:0 auto"></div>
{dias}</div>
<footer>Última actualización: {ahora}</footer></body></html>"""
    open(os.path.join(B, "propuesta", "index.html"), "w").write(pag)
    print("ok", len(cola), "items")


if __name__ == "__main__":
    main()
