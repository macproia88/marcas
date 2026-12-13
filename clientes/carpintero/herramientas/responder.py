"""Agente de Instagram de El carpintero3 (@elcarpintero3f). Reemplaza las respuestas fijas (pedido de Juan 05/12/2026:
"metámosle un robot que interactúe bien, saquemos las respuestas automáticas").

En cada vuelta del reloj (~5 min):
- Mensajes directos: charlas donde lo último lo escribió el cliente (dentro de las 23 h que permite Instagram) -> responde Claude Haiku
  con bot/INSTRUCCIONES.md + lista de precios del catálogo + textos de las publicaciones recientes.
  Si lo último lo escribimos nosotros (o Shuli a mano), no se toca.
- Comentarios (últimos 7 días, sin respuesta de la cuenta): respuesta pública corta y personalizada + mensaje privado
  (respuesta a comentario, Instagram permite 1 por comentario) cuando pregunta algo o pide precio.
Sin ANTHROPIC_API_KEY usa los textos fijos de antes. Repo y logs son públicos: solo se imprimen cantidades.
"""
import datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(AQUI, ".."))
REPO = os.path.abspath(os.path.join(BASE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "quinta-ig", "publicador"))
import conectar  # noqa: E402

USUARIO = "elcarpintero3f"
KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
MODELO = "claude-haiku-5-5"
TOPE_DIA = 300
ESPERA_SEG = 60  # que el cliente termine de escribir
AR = datetime.timezone(datetime.timedelta(hours=-3))
ahora = datetime.datetime.now(AR)
MARCA = "/tmp/carpintero-agente.json"

WHATSAPP = "11 4194-3328"
LINK = "https://wa.me/5491141943328"
DIR = "📍 Showroom: Román Gómez 1893, José Ingenieros (lun a vie 11 a 18:30, sáb 11 a 16)."
FIJO_COM = f"¡Gracias por escribir! 🙌 Te pasamos precio, medidas y colores por WhatsApp al {WHATSAPP} 📲 (link en el perfil)."
FIJO_DM = (f"¡Hola! Gracias por escribirnos 🙌 Para precios, medidas y colores escribinos al WhatsApp {WHATSAPP} 👉 {LINK} "
           f"y te respondemos enseguida.\n{DIR}")


def fecha(s):
    return datetime.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).astimezone(AR)


def lista_precios():
    s = open(os.path.join(BASE, "catalogo", "index.html"), encoding="utf-8").read()
    a, _ = json.JSONDecoder().raw_decode(s[s.find('[{"n"'):])
    filas = []
    for x in a:
        if x.get("pl"):
            filas.append(f"- {x.get('lista') or x['n']} ({x.get('c', '')}): showroom ${x['pl']:,}".replace(",", ".")
                         + (f" | ML ${x['p']:,}".replace(",", ".") if x.get("p") else ""))
    return "\n".join(filas)


def sistema(recientes):
    ins = open(os.path.join(BASE, "bot", "INSTRUCCIONES.md"), encoding="utf-8").read()
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    return (ins + f"\n\n## Hoy\n{dias[ahora.weekday()]} {ahora.strftime('%d/%m/%Y %H:%M')}"
            + "\n\n## LISTA DE PRECIOS (catálogo, precios de showroom)\n" + lista_precios()
            + "\n\n## PUBLICACIONES RECIENTES (los precios que figuran acá son los más nuevos y valen más que la lista)\n" + recientes)


USO = {"llamadas": 0, "in": 0, "out": 0}


def claude(sis, usuario, max_tokens=600):
    body = json.dumps({"model": MODELO, "max_tokens": max_tokens,
                       "system": [{"type": "text", "text": sis, "cache_control": {"type": "ephemeral"}}],
                       "messages": [{"role": "user", "content": usuario}]}).encode()
    r = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST", headers={
        "x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    u = d.get("usage") or {}
    USO["llamadas"] += 1; USO["in"] += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0); USO["out"] += u.get("output_tokens", 0)
    return "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text").strip()


def json_de(t):
    m = re.search(r"\{.*\}", t, re.S)
    return json.loads(m.group(0)) if m else {}


def main():
    if os.path.exists(os.path.join(BASE, "PAUSADO")):  # Juan 13/12: frenar todo lo del carpintero
        print("Carpintero agente: pausado")
        return
    estado = json.load(open(MARCA)) if os.path.exists(MARCA) else {}
    hoy = ahora.strftime("%Y-%m-%d")
    if estado.get("dia") != hoy:
        estado = {"dia": hoy, "usados": 0, "hechos": estado.get("hechos", [])}
    cuentas = json.load(open(os.path.join(REPO, "quinta-ig", "publicador", "cuentas.json"), encoding="utf-8"))
    fila = next(c for c in cuentas if c["usuario"] == USUARIO)
    token = conectar.llave_de(fila)
    ig = fila["ig_id"]
    api = "https://graph.instagram.com/v23.0" if token.startswith("IG") else "https://graph.facebook.com/v23.0"

    def llamar(metodo, ruta, **p):
        p["access_token"] = token
        datos = urllib.parse.urlencode(p).encode()
        req = urllib.request.Request(f"{api}/{ruta}" + ("?" + datos.decode() if metodo == "GET" else ""),
                                     data=None if metodo == "GET" else datos, method=metodo)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode(errors="ignore")
            try:
                cuerpo = json.loads(cuerpo)["error"].get("message", cuerpo)
            except Exception:
                pass
            raise RuntimeError(cuerpo[:200])

    res = {"comentarios": 0, "privados": 0, "dms": 0, "errores": []}
    usar_ia = bool(KEY)
    medias = llamar("GET", f"{ig}/media", fields="id,timestamp,caption", limit=15).get("data", [])
    recientes = "\n\n".join(f"[{fecha(m['timestamp']).strftime('%d/%m')}] {(m.get('caption') or '')[:700]}" for m in medias[:10])
    sis = sistema(recientes) if usar_ia else ""

    def cupo():
        return usar_ia and estado["usados"] < TOPE_DIA

    # 1) Comentarios
    try:
        for m in medias:
            for cm in llamar("GET", f"{m['id']}/comments", fields="id,username,text,timestamp,replies{username}", limit=50).get("data", []):
                if cm.get("username") == USUARIO or (ahora - fecha(cm["timestamp"])).days > 7:
                    continue
                if any(r.get("username") == USUARIO for r in (cm.get("replies") or {}).get("data", [])):
                    continue
                publico, privado = FIJO_COM, ""
                if cupo():
                    try:
                        estado["usados"] += 1
                        j = json_de(claude(sis, (
                            "Es un COMENTARIO público en esta publicación nuestra:\n---\n" + (m.get("caption") or "")[:900] + "\n---\n"
                            f"Comentario: {cm.get('text', '')}\n\n"
                            "Devolvé SOLO un JSON {\"publico\": ..., \"privado\": ...}.\n"
                            "publico: una línea corta (máx. 15 palabras), cálida y con onda, sin precios ni WhatsApp. Si pregunta precio o info, "
                            "decile que le escribimos por privado (variando la frase). Si etiqueta a alguien o hace un chiste, seguile el juego. "
                            "Si es spam u ofensivo, \"\".\n"
                            "privado: si pregunta algo, pide precio, comenta PRECIO o muestra interés, el mensaje privado que le mandamos "
                            "(respondé su consulta con los datos que tenés y cerrá con el WhatsApp y el showroom). Si no amerita, \"\".")))
                        publico, privado = j.get("publico", "").strip(), j.get("privado", "").strip()
                    except Exception as e:
                        res["errores"].append("ia comentario: " + str(e)[:100])
                if privado:
                    try:
                        llamar("POST", f"{ig}/messages", recipient=json.dumps({"comment_id": cm["id"]}),
                               message=json.dumps({"text": privado[:950]}))
                        res["privados"] += 1
                    except Exception as e:
                        res["errores"].append("privado: " + str(e)[:120])
                        if publico and "privado" in publico.lower():
                            publico = FIJO_COM
                if publico:
                    try:
                        llamar("POST", f"{cm['id']}/replies", message=publico[:300])
                        res["comentarios"] += 1
                    except Exception as e:
                        res["errores"].append("respuesta comentario: " + str(e)[:120])
    except Exception as e:
        res["errores"].append("comentarios: " + str(e)[:150])

    # 2) Mensajes directos
    try:
        convs = llamar("GET", f"{ig}/conversations", platform="instagram", limit=40,
                       fields="id,updated_time,participants,messages.limit(12){id,from,message,created_time}").get("data", [])
    except Exception as e:
        convs = []
        res["errores"].append("mensajes: " + str(e)[:150])
    for c in convs:
        msgs = (c.get("messages") or {}).get("data", [])
        if not msgs:
            continue
        ultimo = msgs[0]
        if (ultimo.get("from") or {}).get("username") == USUARIO or not (ultimo.get("message") or "").strip():
            continue
        edad = ahora - fecha(ultimo["created_time"])
        if edad > datetime.timedelta(hours=23) or edad < datetime.timedelta(seconds=ESPERA_SEG):
            continue
        hechos = estado.setdefault("hechos", [])
        if ultimo.get("id") in hechos:  # ya se respondió o falló este mismo mensaje: no gastar otra llamada
            continue
        cliente = next((p for p in (c.get("participants") or {}).get("data", []) if p.get("username") != USUARIO), {})
        if not cliente.get("id"):
            continue
        texto = FIJO_DM
        if cupo():
            charla = "\n".join(f"[{fecha(x['created_time']).strftime('%d/%m %H:%M')}] "
                               f"{'NOSOTROS' if (x.get('from') or {}).get('username') == USUARIO else 'CLIENTE'}: {x.get('message') or '[adjunto]'}"
                               for x in reversed(msgs))
            try:
                estado["usados"] += 1
                texto = claude(sis, "Charla por mensaje directo (de más vieja a más nueva):\n" + charla
                               + "\n\nEscribí SOLO el próximo mensaje nuestro para el cliente.")
            except Exception as e:
                res["errores"].append("ia mensaje: " + str(e)[:100])
        else:
            # sin IA: el texto fijo como máximo una vez cada 3 días por charla
            if any((x.get("from") or {}).get("username") == USUARIO and "escribinos al WhatsApp" in (x.get("message") or "")
                   and (ahora - fecha(x["created_time"])).days < 3 for x in msgs):
                continue
        if not texto:
            continue
        try:
            llamar("POST", f"{ig}/messages", recipient=json.dumps({"id": cliente["id"]}), message=json.dumps({"text": texto[:950]}))
            res["dms"] += 1
        except Exception as e:
            res["errores"].append("respuesta mensaje: " + str(e)[:120])
        if ultimo.get("id"):
            estado["hechos"] = (estado.get("hechos", []) + [ultimo["id"]])[-300:]

    json.dump(estado, open(MARCA, "w"))
    linea = (f"{ahora.strftime('%d/%m %H:%M')} {'IA' if usar_ia else 'textos fijos'} · hoy: {estado['usados']} respuestas con IA · "
             f"esta vuelta: {res['comentarios']} comentarios, {res['privados']} privados, {res['dms']} mensajes · errores: {res['errores']}")
    if res["comentarios"] or res["privados"] or res["dms"] or res["errores"] or not os.path.exists(os.path.join(BASE, "bot", "estado.txt")):
        open(os.path.join(BASE, "bot", "estado.txt"), "w").write(linea + "\n")
    print(f"Carpintero agente ({'IA' if usar_ia else 'textos fijos'}): {res['comentarios']} comentarios, {res['privados']} privados, "
          f"{res['dms']} mensajes, IA {USO['llamadas']} llamadas hoy {estado['usados']}, errores: {res['errores']}")


if __name__ == "__main__":
    main()
