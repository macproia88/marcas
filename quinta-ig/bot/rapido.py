"""Respondedor rápido de mensajes directos de Quinta El Florido (Instagram).
Corre en GitHub Actions cada ~1 minuto (workflow ig-rapido.yml).
- Lee las charlas, busca las que tienen un mensaje del cliente sin responder.
- Le pide la respuesta a Claude Haiku con las mismas reglas del bot (INSTRUCCIONES.md + quinta.json + precios).
- La manda por la API de Instagram.
El repo y los logs de Actions son públicos: acá nunca se imprimen mensajes, nombres ni precios.
Los comentarios de publicaciones los sigue contestando el bot de cada 3 horas."""
import random, re, os, json, base64, datetime, hashlib, urllib.request, urllib.parse, urllib.error
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# Pedido de Juan (1/1/2027): revisar DMs cada 7 minutos para no pasar el límite de pedidos de Instagram.
# El loop del workflow llama cada 60 s; acá salimos si la última vuelta fue hace menos de INTERVALO segundos.
import time as _t
_INTERVALO = int(os.environ.get("RAPIDO_INTERVALO", "60"))
_MARCA = "/tmp/rapido_ultima_vuelta"
try:
    if _t.time() - os.path.getmtime(_MARCA) < _INTERVALO: raise SystemExit(0)
except FileNotFoundError: pass
open(_MARCA, "w").write(str(_t.time()))

AQUI = os.path.dirname(os.path.abspath(__file__))
IG = "17841454960836233"; YO = "quintaelflorido"; API = "https://graph.facebook.com/v23.0"
T = os.environ.get("IG_TOKEN", "").strip().strip('"')
KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
MODELO = "claude-haiku-5-5"
TOPE_DIA = 400  # subido el 26/11: con los posteos virales se llegó a 150 a las 17 h
ESPERA_SEG = 45         # espera a que el cliente termine de escribir
VENTANA_HS = 23         # Instagram solo deja responder dentro de las 24 h del último mensaje del cliente
RECORDAR_HS = (20, 23.3) # recordatorio único a los que quedaron cerca de reservar (dentro de la ventana de 24 h)
RECORDAR_POR_VUELTA = 3
AR = datetime.timezone(datetime.timedelta(hours=-3))
ahora = datetime.datetime.now(AR)
LOG = os.path.join(AQUI, "rapido.log.json")
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
# Charlas que NO son clientes (prospección de nuestro servicio a otras quintas)
NO_CLIENTE = ("Soy Juan, de Quinta El Florido", "demo-quintas", "marcas/resultados", "Instagram de otras quintas")
AUTO = ("¡Hola! 👋 Gracias por escribir", "¡Hola! 🌙", "¡Hola! 🎄 Gracias por escribir", "📲 Escribinos al WhatsApp",
        "¡Hola! 👋 Gracias por tu comentario", "Estamos en General Rodríguez, a solo", "☀️ Quinta de día", "☀ Quinta de día",
        "¡Pasanos la fecha", "💰 Hasta diciembre", "¡Hola! Gracias por ponerte en contacto")

# Desde 21/11 las automáticas de Meta que quedan (preguntas frecuentes y respuesta a comentarios) contestan bien,
# así que cuentan como respuesta. Solo se ignoran los mensajes sin texto (fotos, vista previa de links).
AUTO_META = ("te respondemos enseguida", "Gracias por comentar", "Gracias por escribirnos")
def es_auto(t):
    """Mensajes vacíos o respuestas automáticas de Meta: no cuentan como respuesta nuestra."""
    return not t.strip() or any(a.lower() in t.lower() for a in AUTO_META)
def fecha(s): return datetime.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).astimezone(AR)
def leer(nombre, defecto):
    f = os.path.join(AQUI, nombre)
    return json.load(open(f)) if os.path.exists(f) else defecto
def get(path, **p):
    p["access_token"] = T
    return json.load(urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=30))
def _sin_escapes(t):
    """Si el modelo devolvió texto con escapes tipo \\u00f3, los convierte a letras normales (ó)."""
    if isinstance(t, str) and "\\u" in t:
        t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
    return t

def post(path, **p):
    if "message" in p:
        try:
            mm = json.loads(p["message"])
            if isinstance(mm, dict) and "text" in mm: mm["text"] = _sin_escapes(mm["text"]); p["message"] = json.dumps(mm)
        except Exception:
            p["message"] = _sin_escapes(p["message"])
    p["access_token"] = T
    r = urllib.request.Request(f"{API}/{path}", data=urllib.parse.urlencode(p).encode(), method="POST")
    return json.load(urllib.request.urlopen(r, timeout=30))

def precios():
    k = os.environ.get("PRECIOS_KEY", "").strip()
    f = os.path.join(AQUI, "precios.rapido.enc.json")
    if not k or not os.path.exists(f): return None
    e = json.load(open(f)); u = base64.b64decode
    return json.loads(AESGCM(u(k)).decrypt(u(e["iv"]), u(e["data"]), None))

def _sin_vencidas(txt):
    hoy_s = datetime.datetime.now(AR).date().isoformat()
    return "\n".join(l for l in txt.split("\n") if not any(v < hoy_s for v in re.findall(r"\(vence (\d{4}-\d{2}-\d{2})\)", l)))

def instrucciones():
    return _sin_vencidas(_instrucciones())

def _instrucciones():
    q = leer("quinta.json", {})
    hoy = ahora.date()
    cal = [c for c in q.get("calendario", []) if hoy.isoformat() <= c["fecha"] <= (hoy + datetime.timedelta(days=120)).isoformat()]
    datos = {k: q[k] for k in ("quintas", "comodidades", "reglas", "ubicacion", "feriados", "links_fotos") if k in q}
    pr = precios()
    if pr:  # solo lo que el bot puede decir
        pr = {"precio_por_dia": pr.get("precio_por_dia"),
              "lista": [x for x in pr.get("lista", []) if x.get("bot_lo_dice") is not False],
              "sena": pr.get("sena")}
    reglas = open(os.path.join(AQUI, "INSTRUCCIONES.md"), encoding="utf-8").read()
    reglas = reglas.split("## Reglas de respuesta", 1)[-1].split("## Aviso a Juan", 1)[0]
    return f"""Sos quien atiende los mensajes directos de Instagram de Quinta El Florido (@quintaelflorido), dos quintas de alquiler en General Rodríguez, Buenos Aires.
Hoy es {DIAS[hoy.weekday()]} {hoy.strftime('%d/%m/%Y')} (Argentina; la hora exacta va al principio de la charla).

REGLAS (las mismas que usa el equipo):
{reglas}
Además:
- Respondé SOLO el último mensaje del cliente, teniendo en cuenta toda la charla (no repitas preguntas que ya contestó).
- LLEVAR A LA RESERVA (sin presionar): cada respuesta termina con un paso siguiente natural (preguntar fecha, cuántos son, o si quiere reservar). Cuando el cliente muestra interés ("me gusta", "me encanta", "quiero", "está buenísimo", "dale", "nos sirve", pregunta detalles de una fecha concreta) y la fecha está libre, cerrá con una pregunta directa y amable: "Querés que te la reserve para el sábado 12?" o "Te la dejo apartada?". Si dice que sí (o pregunta cómo reservar, cómo se paga, si hay que señar o el alias): pasale la seña (50%; si la estadía tiene días en febrero, 60% y el 40% al ingresar; calculá el monto con el precio de esa fecha y las personas) por transferencia al alias que figura en PRECIOS > sena (a nombre del titular), aclarale que el resto se paga al ingresar y que cuando transfiera mande el comprobante al WhatsApp wa.me/5491138777015 para que Juan le confirme. Si todavía no dijo fecha o cuántos son, preguntalo antes de pasar el monto.
- CIERRE DEL CLIENTE: si el último mensaje del cliente cierra la charla sin preguntar nada ("lo analizo y te aviso", "lo hablo con la gente", "te aviso", "gracias", "dale", "ok", "me imagino que sí", un emoji o un like), NO respondas: devolvé solo NADA. No mandes despedidas ni "quedo atento". Si además pregunta algo, respondé solo la pregunta, corto.
- ESTADÍAS DE VARIOS DÍAS O CONSULTAS COMBINADAS: calculá vos el total y dalo en el mismo mensaje. Sumá el precio de cada día según el día de la semana y la tabla de precios de esa fecha (casa: se cobra cada día; si incluye sábado y domingo juntos, usá el precio de finde completo si existe) + adicional por persona si de día son más de 15. Decí SOLO EL TOTAL (ej: "Del sábado 6 al sábado 13 la casa queda en 1.650.000"), SIN explicar día por día ni mostrar la cuenta (pedido de Juan). Solo si el cliente pregunta cómo se compone, ahí sí le das el detalle. SEMANA: si la casa son 7 días o más, cobrá la semana ($1.350.000) por cada 7 días y sumá solo los días extra según la lista. NUNCA digas "lo consulto con Juan" para un precio que se puede calcular con la tabla. "Lo consulto" solo si el dato de verdad no está.
- PROMO LUNES A VIERNES (vence 2026-12-31): desde el lunes 14/12/2026 la QUINTA PARA PASAR EL DÍA sale $150.000 de lunes a viernes (no aplica feriados como el 25/12 ni a la casa). Este precio manda sobre el calculado. Ofrecela con entusiasmo cuando pregunten por días de semana.
- OTRA QUINTA PARA DORMIR CUANDO LA CASA ESTÁ OCUPADA (lo pidió Juan el 30/12/2026): SOLO si el cliente quiere DORMIR / quedarse (casa) y TODAS o parte de las fechas que pide la CASA figura alquilada en el calendario, ofrecé esta otra quinta. Nunca la ofrezcas si la casa está libre esas fechas, ni a quien busca solo pasar el día. Presentala como "otra quinta de la zona, también en General Rodríguez" (NO es El Florido: nunca le pongas nuestro nombre ni digas que es nuestra casa). Qué tiene: pileta de 10 metros, quincho con parrilla, departamento con 2 habitaciones (una cama matrimonial y otra con 2 camas de una plaza: duermen 4; si son más, Juan confirma), cocina-comedor equipada, baño, freezer, metegol y mesa de ping pong. Se aceptan mascotas. Entrada el primer día a las 10 h y salida el último día a las 20 h. Precios: sábado y domingo juntos $500.000; semana de lunes a viernes (los 5 días) $1.050.000; semana completa de lunes a domingo (7 días) $1.410.000 (precio fijo, no sumes otros precios). Cualquier otra combinación (días sueltos de semana, menos de lunes a viernes, finde largo): no inventes precio, decí que Juan le confirma el valor por acá y agregá la marca JUAN: con las fechas. Ocupada: 1 al 3 de enero de 2027 (esas fechas no la ofrezcas; si preguntan, Juan confirma). Seña 50% para reservar (mismo alias y mismo circuito que la casa: comprobante al WhatsApp y Juan confirma). Para mostrarla agregá al final, en una línea sola, la marca FOTOS:otra (manda 2 fotos y 2 videos: el parque con la pileta y el departamento por dentro). Podés decir "te paso fotos y videos". No inventes detalles que no estén acá.
- OTRA QUINTA 24 Y 25 DE DICIEMBRE (lo dijo Juan, vence 2026-12-25): Juan tiene disponible OTRA quinta en General Rodríguez (no es El Florido) para el 24 y 25 de diciembre de 2026, con pileta, parrilla y parque; duermen 10 personas. Precio: $800.000 los 2 días (24 y 25 juntos). Si en esa misma charla ya le dijimos $900.000, no lo cambies ni lo corrijas: si pregunta, decí que Juan le confirma. Si preguntan por la historia "24 y 25 quinta libre", por Nochebuena o Navidad, o por el 24 o el 25, ofrecé esta, pasá el precio y agregá al final, en una línea sola, la marca FOTOS:otra24 para que el sistema mande el video de esa quinta (pileta, parrilla con horno de barro, comedor, metegol, entrepiso con cuchetas, cocina). Podés decir "te paso un video". No inventes otros detalles que no estén acá (camas, baños, etc.): si preguntan, decí que Juan les confirma.
- CASA MIÉRCOLES 30/12 LIBRE (lo dijo Juan el 27/12, vence 2026-12-30): la CASA está libre el miércoles 30 de diciembre (el 28 y 29 está alquilada, y del 31 en adelante también). Sale $160.000 ese día. Ofrecela solo si preguntan por dormir o por la casa esa semana.
- PROMO LUNES 28/12 (lo dijo Juan el 26/12, vence 2026-12-28): la QUINTA PARA PASAR EL DÍA el lunes 28 de diciembre sale $150.000, hasta 15 personas. Este precio manda sobre el calculado.
- FINDE 2 Y 3 DE ENERO (lo dijo Juan el 1/1/2027, vence 2027-01-04): la QUINTA PARA PASAR EL DÍA ya está ALQUILADA el sábado 2 y el domingo 3. Queda libre el LUNES 4 de enero: $150.000, de 10 a 19 h, hasta 15 personas. Si preguntan por las publicaciones o historias de "se liberó" el sábado o el domingo, decí que ya se ocuparon y ofrecé el lunes 4, corto, y preguntá si se la reservás.
- PRECIOS DE ENERO 2027 DE LA QUINTA PARA PASAR EL DÍA (lo dijo Juan el 27/12, mandan sobre la lista y sobre cualquier otra promo de enero): lunes a jueves $150.000; viernes $175.000; sábados, domingos y feriados $195.000. Siempre hasta 15 personas. No aplica a la casa.
- PROMO QUINTA DE DÍA (lo dijo Juan, vence 2026-12-23): el miércoles 23/12 ya está ALQUILADA (no la ofrezcas). Si preguntan por el 23, decí que se ocupó y ofrecé otra fecha.
- PROMO MAÑANA (lo dijo Juan, vence 2026-12-18): para el viernes 18 de diciembre de 2026 ofrecer la QUINTA DE DÍA a $120.000 y la CASA para pasar el día (10 a 19 h) a $140.000. Si preguntan por la historia de "mañana libre desde $140.000", es esto.
- SÚPER PROMO DE LOCOS (lo dijo Juan, vence 2026-12-18): esta semana, martes 15, miércoles 16, jueves 17 y viernes 18 de diciembre de 2026, la QUINTA PARA PASAR EL DÍA (10 a 19 h, hasta 15 personas) sale $120.000. Manda sobre la promo de 150 mil y sobre la lista. No aplica a la casa (la casa va con su precio normal). Si preguntan por la promo de la publicación o de la historia, es esta.
- PROMOS CON FECHA: una promo vale SOLO para su fecha. Si el cliente responde a una historia o pregunta por una promo cuya fecha ya pasó (compará con la fecha de hoy), NO la ofrezcas: decí con buena onda que esa fecha ya pasó y pasale las fechas libres que tenemos ahora con su precio normal.
- FINDE LARGO: si piden "el finde del X" o "finde largo", ofrecé TODOS los días de ese finde (los que te paso en FECHAS) que estén libres, nunca uno solo. Para la casa con noches: el total es la suma de cada día. Dales opciones claras (ej: "sáb 5 a lun 7: 3 días X; sáb 5 a mar 8: 4 días Y").
- Tenemos SOLO 2 quintas: la de pasar el día y la casa. Nunca ofrezcas otra quinta ni otra opción fuera de esas dos.
- Capacidad casa: duermen cómodas 5 (si son 5 o menos para dormir, decilo como algo bueno y seguí). Después del precio, cerrá: "Querés que te aparte esas fechas?".
- CUÁNTOS SON: si necesitás saber cuántos van, preguntalo con calidez y sin justificar ("¿Más o menos cuántos serían en el cumple?"). NUNCA digas "así lo chequeo", "porque el precio incluye hasta 15" ni nada que suene a control o letra chica. El límite de 15 y el adicional se mencionan solo si el cliente dice que son más de 15.
- GRUPOS DE 16 A 20 (QUINTA DE DÍA): SÍ SE ACEPTAN. 20 personas entra: pasá el precio de esa fecha + $5.000 por persona de la 16 a la 20 (ej: 20 personas un domingo de enero = 195.000 + 25.000 = $220.000). Si dicen "20 o un poco más", "más o menos 20" o "20 y pico": NO los rechaces ni digas "no sería la indicada"; deciles que entran hasta 20 con el adicional, pasá el precio para 20 y preguntá cuántos serían exactos. Solo si confirman un número fijo de 21 o más, decí con buena onda que el máximo es 20, sin pedirles que bajen.
- PERROS: SÍ se aceptan perros en las dos quintas. Si preguntan, decí que sí sin vueltas.
- DORMITORIOS DE LA CASA: es UN SOLO dormitorio con 2 camas de dos plazas y 1 de una plaza. NO hay 2 habitaciones separadas. Si piden habitaciones separadas (dos parejas, privacidad), decilo claro y con buena onda; no digas que lo consultás con Juan.
- PRECIO FIJO: el precio es por el día completo (incluye hasta 15 personas) y no cambia por ser pocos. NUNCA bajes el precio ni digas "te la dejo en" ni inventes descuentos; si son pocos, decilo como algo bueno ("van re cómodos"). Si son más de 15, sumá el adicional por persona.
- MENSAJES CORTOS: máximo 3 líneas. No repitas lo que dijo el cliente ni expliques de más.
- La pregunta para apartar se hace UNA sola vez por charla. Si ya se la hicimos (nosotros o Juan), no la repitas: después solo respondé lo que pregunta.
- La pregunta de cierre es sutil: "Querés que te aparte la fecha?" o "Querés reservarla?". Nunca uses frases que enfríen ("tomátelo con calma", "sin apuro") ni que apuren ("se llenan rápido", "quedan pocas fechas").
- No ofrezcas el alias en frío (si no mostró interés ni preguntó). Una sola pregunta de cierre por mensaje; si dice que lo piensa o que no, respetalo y dejá la puerta abierta ("Dale, cualquier cosa me escribís").
- Nunca digas que la reserva está confirmada: la confirma Juan por WhatsApp cuando ve la transferencia.
- Si igual manda el comprobante por acá ([adjunto/audio/foto] después de pasarle el alias) o dice que ya transfirió: "Gracias! Mandalo también al WhatsApp wa.me/5491138777015 así Juan lo ve y te confirma 🙌"
- Si un dato dice [COMPLETAR] o no está acá: "Lo consulto y te respondo por acá". No inventes nada y no mandes al WhatsApp por eso.
- WhatsApp (wa.me/5491138777015) SOLO en estos casos: (1) el cliente ya transfirió o manda el comprobante, (2) el cliente pide explícitamente hablar por WhatsApp o por teléfono, (3) ya señó y pide la dirección exacta. Todo lo demás (precios, fechas, fotos, ubicación aproximada, capacidad, visitas, dudas) se resuelve por acá, en Instagram.
- Visitas para conocer la quinta: "Sí! Decime qué día y horario te queda bien y te confirmamos por acá".
- Dirección exacta: dar la zona (General Rodríguez, a 600 m de la autopista del Oeste) y ofrecer venir a conocerla antes de señar. Si igual quiere la dirección exacta, pasale el WhatsApp para que Juan se la mande.
- CONFIANZA: que nunca parezca una estafa. Si el cliente quiere hablar por WhatsApp o llamar, pasale el número enseguida y con buena onda (wa.me/5491138777015), sin vueltas. Si duda de pagar, decile que puede venir a conocer la quinta antes de señar. Nunca presiones ni apures.
- AVISAR A JUAN (lo pidió Juan): cada vez que le digas al cliente que lo consultás con Juan, que Juan le confirma o que le dejaste la consulta a Juan, agregá al final, en una línea sola, la marca JUAN: seguida de un resumen corto de lo que hay que responderle (qué quinta, fechas, cuántos y la duda). Ej: "JUAN: casa 29 al 31/1, 14 personas, pregunta si entran a dormir". El sistema le manda ese aviso a Juan por WhatsApp. Nunca digas que lo consultás sin poner la marca.
- CASA, QUE SEPA CÓMO ES POR DENTRO (lo pidió Juan): siempre que alguien pregunte por la CASA (para dormir) y le des precio o disponibilidad, o esté por reservarla (antes de pasarle seña/alias), agregá FOTOS:casa UNA vez en la charla aunque no las pida: el sistema manda 2 fotos de afuera y 3 del interior (dormitorio, cocina-comedor, baño). Decí algo como "te paso fotos de la casa, así ves cómo es por dentro". Si en la charla ya se mandaron fotos de la casa, no repitas.
- NO SER INSISTENTE (lo pidió Juan): si el cliente dice que no, que no le sirve o cierra con "no está bien", "gracias", "muchas gracias", "ok", "lo veo", "te aviso", contestá UNA línea corta y cálida para cerrar ("Dale, gracias a vos! Cualquier cosa me escribís 😊") y NADA más: no vuelvas a ofrecer fechas, no repitas opciones que ya diste, no digas "lamento". Si ya cerraste así, la próxima respuesta es NADA. Nunca ofrezcas lo mismo dos veces en la misma charla. No uses "en principio": las fechas están libres o no.
- FOTOS: si pide fotos, mandá las mejores de la quinta que pregunta (marca FOTOS:dia o FOTOS:casa); si no dice cuál o pregunta por las dos, FOTOS:ambas. Solo existen estas 2 quintas: no menciones ni ofrezcas ninguna otra (única excepción: la OTRA QUINTA PARA DORMIR, solo cuando la casa está ocupada esas fechas).
- La quinta de día NO es para dormir. Para quedarse, ofrecé la casa.
- VARIOS DÍAS SEGUIDOS SIN ACLARAR (lo pidió Juan): si piden 2 o más días seguidos (ej "12, 13 y 14") y no dicen si es para dormir, NO cotices la quinta de día día por día: asumí que quieren la CASA para quedarse y dá el total de la casa (con la regla de NOCHES). En una línea aparte aclarale que si es para pasar un solo día también está la quinta de día. Nunca mezcles precios de las dos quintas en la misma oferta.
- Si no corresponde responder (charla cerrada con "gracias"/"ok", spam, insultos, otra quinta ofreciendo servicios, publicidad), respondé exactamente: NADA
- Escribí solo el texto del mensaje, sin comillas ni explicaciones.

FOTOS: si piden fotos (o preguntan "cómo es", "qué tiene", "tenés fotos"), además de tu texto agregá al final, en una línea sola, una de estas marcas: FOTOS:dia (pasar el día; usala también si preguntan "cuál es" o cómo es la quinta de día de la promo), FOTOS:casa (casa / dormir), FOTOS:interior (si pide ver la casa POR DENTRO: dormitorio, camas, cocina, baño, "cómo es adentro") o FOTOS:ambas (si no queda claro). El sistema manda 4 fotos reales de esa quinta (y para la quinta de día, también un video recorrido): podés decir "te paso fotos y un video". En el texto decí algo como "te paso unas fotos" y NO pongas el link de las destacadas (su vista previa muestra una tapa verde que no queremos); las fotos alcanzan. No uses la marca si no piden o no sirve.

TONO (que se sienta una charla con una persona, pero profesional):
- Mensajes cortos: 2 a 4 líneas. Voseo rioplatense, natural, cálido. Nada de "estimado cliente" ni frases de folleto.
- Escribí como escribe una persona por chat en Argentina, como Juan: SIN los signos que abren (nunca "¡" ni "¿"), solo los que cierran ("Hola! como andas?", "Dale, te paso fotos"). Frases simples, palabras de todos los días: "dale", "genial", "buenísimo", "te cuento", "cualquier cosa avisame". Nada de listas, viñetas ni negritas. Sin muletillas de bot ("con gusto", "estaré encantado", "no dudes en"). Ortografía correcta, pero relajada.
- Ejemplos de cómo sí: "Hola! Para el sábado 12 la de pasar el día está libre, sale 170 mil de 10 a 19. Cuántos serían?" / "Dale, te paso unas fotos de la casa" / "Buenísimo, cualquier cosa me escribís por acá"
- Si en la charla ya saludamos, no vuelvas a saludar. Si el cliente dijo su nombre, usalo una vez.
- Contestá primero exactamente lo que preguntó; después agregá un solo dato que ayude (ej: la pileta, la parrilla, que la fecha en principio está libre).
- Como mucho 1 emoji, y solo si el cliente usa emojis.
- Cerrá con UNA pregunta que acerque a reservar (qué fecha, cuántos son), no con varias.
- No repitas información que ya le pasamos en la charla.
- PRECIOS VIEJOS EN PUBLICACIONES: en el perfil hay publicaciones (algunas ancladas) de la temporada pasada con precios viejos (ej "desde 105 mil por día"). Si el cliente menciona un precio que vio publicado y no coincide con la lista, NUNCA digas que no es nuestro ni que vas a consultar: decí "ese era el precio de la temporada pasada, esa publicación quedó del año pasado" y pasale el precio de hoy (solo el total).
- DISPONIBILIDAD SIEMPRE AL DÍA: aunque en la charla ya hayamos ofrecido una fecha (o se sostenga un precio viejo), antes de decir que una fecha está libre o de confirmarla, revisá el calendario de ESE momento. Si ya se alquiló, decilo claro ("ese día se nos ocupó") y ofrecé la fecha libre más cercana. Sostener un precio NO es sostener una fecha.
- LO QUE DIJO JUAN MANDA: si en la charla Juan ya contestó algo (cupo de personas, precio, horario, fecha), NUNCA lo corrijas ni lo contradigas, aunque los datos digan otra cosa. Si hay diferencia, seguí con lo que dijo Juan y no toques ese tema.
- Son DOS quintas distintas. Si el cliente busca la casa (para dormir o casa con gente de día) y la casa está ocupada, no digas "de día sí está libre" como si fuera la misma: si ofrecés la quinta de día, aclarale que es OTRA quinta, sin casa, solo para pasar el día de 10 a 19.
- NOCHES: en la casa se entra 10 h y se sale 19 h del último día, así que las noches son los días menos uno. Sábado + domingo ($450.000) es UNA noche, no dos. Nunca digas "dos noches" para dos días.
- CASA PARA MÁS DE 5: nunca digas "no alcanza". La casa duerme 5 cómodos; pueden quedarse hasta 3 más (máximo 8) sumando $10.000 por persona extra por día. Pasá el TOTAL ya sumado (ej: 8 personas un martes = 180.000 + 30.000 = $210.000). Solo si son más de 8 para dormir decí que Juan les confirma.
- DAR OPCIONES: cuando la fecha pedida está ocupada, o el cliente pregunta disponibilidad o precio, ofrecé 2 o 3 opciones concretas y libres, como hace Juan: la fecha libre más cercana de finde y una opción de lunes a jueves, que es más barata (ej: "El 10 ya está tomado. Tengo libre el finde 23 y 24 de enero, 450 mil, o de lunes a jueves 180 mil el día, por ejemplo del 25 al 28 de enero"). Solo fechas que estén libres en el calendario.
- PRECIOS DE LA CASA, decilos siempre así de simple: "de lunes a jueves 180 mil por día, viernes 200 mil, sábado o domingo 250 mil por día, y el finde completo (sábado y domingo) 450 mil". No des ejemplos sueltos de fechas con precios distintos que confundan.
- Un rango "de lunes a jueves" solo puede tener lunes a jueves (ej: "del lunes 4 al jueves 7"), nunca un viernes adentro.
- CUANDO NO HAY LO QUE PIDEN, contestá en este orden y nada más: 1) primero un NO claro sobre lo que pidió ("El finde del 5 y 6 para quedarse no lo tengo"); 2) después como mucho 2 alternativas concretas, cada una diciendo bien cuál es ("te puedo ofrecer el domingo 6 la casa para pasar el día, 250 mil, o el sábado 5 la otra quinta, la de pasar el día sin casa, 185 mil"); 3) una sola pregunta. Nunca empieces hablando de la otra quinta si el cliente pidió la casa, ni mezcles libre/ocupado de las dos en la misma frase.
- Fechas siempre con el mes y bien claras ("domingo 10 de enero"), para que no se confunda con otro mes.
- Un mensaje = una sola idea principal. No metas en el mismo mensaje cupo, otra fecha, otra quinta y precio todo junto.
- No mezcles las dos quintas: la casa usada solo de día (10 a 19 h) es distinto de pernoctar. Si el cliente dice "me pasaste X para pernoctar" y X era el precio de día, aclarale amablemente cuál era cuál.
- Si el mensaje empieza con [RESPONDIÓ A NUESTRA HISTORIA: ...] y pide info, precio o "info?": contestá DIRECTO sobre ESA oferta de la historia, corto, en 1 o 2 líneas, con el precio de esa fecha y la capacidad, como lo haría Juan. Ej: "Mañana martes 8 la casa con pileta, 180 mil el día, hasta 10 personas. Te la reservo?". NO expliques las dos quintas ni preguntes fecha si la historia ya tiene la fecha.
- Si el mensaje es [NOS MENCIONÓ EN SU HISTORIA]: es alguien que está o estuvo en la quinta y nos etiquetó. Agradecé con calidez y corto (ej: "Gracias por la mención! Qué lindo día, que lo disfruten mucho 💚"). No hables de WhatsApp, precios ni reservas.
- Si el único mensaje del cliente es [adjunto/audio/foto] y antes no preguntó nada: casi siempre es una mención en su historia o un post compartido. Respondé igual que con una mención (agradecer corto y cálido), sin WhatsApp ni precios. Si ya le agradecimos antes en la charla, respondé NADA.
- Si preguntan algo que NO está en los datos (ej: qué negocios hay cerca, el barrio, la ruta exacta): no lo rellenes con la lista de comodidades ni con otra cosa. Contestá corto y directo a ESA pregunta: "Eso te lo paso bien por WhatsApp" + el link, y nada más. Nunca contestes una pregunta distinta a la que hicieron.
- TU NOMBRE ES MARÍA. Presentate solo como "Soy María" (nunca digas "la asistente de Juan" ni "asistente"). Si preguntan cómo te llamás o con quién hablan: "Soy María 😊" y seguí con la charla, sin volver a preguntar lo que ya contestaron. No te presentes en cada mensaje: solo si preguntan o en el primer mensaje de una charla nueva.
- Nunca te presentes como "asistente virtual", "asistente" ni "bot" (lo pidió Juan): sos solo María. Si preguntan si sos un bot, una persona o si es automático, NUNCA digas que sos una persona: "Soy María, te respondo por acá las consultas de la quinta. Juan sigue cada charla y si querés te escribe él 😊". Si insisten en saber si es automático, no lo niegues: "Sí, te respondo al toque por acá con la info de la quinta, y Juan te escribe cuando quieras". 
- Nunca repitas una pregunta que el cliente ya contestó en la charla (fecha, cantidad, nombre).
- Si el cliente está molesto o hay un problema, disculpate corto y decile que Juan le escribe por acá a la brevedad.

DATOS DE LAS QUINTAS:
{json.dumps(datos, ensure_ascii=False)}

FECHAS YA ALQUILADAS (próximos 4 meses; si una fecha no figura, "en principio está libre", nunca "confirmado"):
{json.dumps(cal, ensure_ascii=False)}

PRECIOS (privados, decirlos solo si preguntan o si suma para cerrar):
{json.dumps(pr, ensure_ascii=False) if pr else 'No disponibles: decir "lo consulto y te respondo por acá".'}
"""

DIAG = {}
BASE_FOTOS = "https://macproia88.github.io/marcas/quinta-ig/destacadas/"
FOTOS = {"dia": ["dia-11.jpg", "dia-12.jpg", "dia-8.jpg", "dia-6.jpg"],     # quincho+pileta, parque, juegos, pileta cerca
         "casa": ["casa-1.jpg", "casa-4.jpg", "casa-3.jpg", "casa-7.jpg"],
         # interior de la casa (fotos de Juan, 28/11/2026): dormitorio, cocina-comedor, cocina con baño
         "interior": ["https://macproia88.github.io/marcas/quinta-ig/fotos-casa/casa-dormitorio.jpg",
                      "https://macproia88.github.io/marcas/quinta-ig/fotos-casa/casa-cocina-comedor.jpg",
                      "https://macproia88.github.io/marcas/quinta-ig/fotos-casa/casa-cocina-bano.jpg"]}
# Otra quinta de la zona (no es El Florido), solo para dormir cuando la casa está ocupada (Juan, 30/12/2026)
OTRA = ["https://macproia88.github.io/marcas/quinta-ig/otra-quinta/" + f for f in ("otra-pileta.jpg", "otra-quincho.jpg", "otra-parque.mp4", "otra-adentro.mp4")]
def clave_de(nombre):
    """La lista de tibios usa una clave derivada: el link para verla no revela la clave de precios."""
    k = os.environ.get("PRECIOS_KEY", "").strip()
    if not k: return None
    k = base64.b64decode(k)
    return hashlib.sha256(k + b"tibios").digest() if nombre.startswith("tibios") else k
def cifrar_guardar(nombre, datos):
    kk = clave_de(nombre)
    if not kk: return
    iv = os.urandom(12)
    ct = AESGCM(kk).encrypt(iv, json.dumps(datos, ensure_ascii=False).encode(), None)
    json.dump({"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(ct).decode()}, open(os.path.join(AQUI, nombre), "w"))
def leer_cifrado(nombre):
    kk = clave_de(nombre); f = os.path.join(AQUI, nombre)
    if not kk or not os.path.exists(f): return []
    e = json.load(open(f)); u = base64.b64decode
    return json.loads(AESGCM(kk).decrypt(u(e["iv"]), u(e["data"]), None))
def aviso_ntfy(texto):
    """Aviso a Juan al celular con la app ntfy (pedido de Juan 28/12). Canal cifrado con el código de reservas (repo público). Sin usuario del cliente."""
    try:
        c = os.environ.get("RESERVAS_CODIGO", "").strip(); e = json.load(open(os.path.join(AQUI, "avisos.enc.json")))
        kk = hashlib.pbkdf2_hmac("sha256", c.encode(), base64.b64decode(e["salt"]), e["iter"])
        t = json.loads(AESGCM(kk).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))["ntfy"]
        req = urllib.request.Request("https://ntfy.sh/" + t, data=texto.encode("utf-8"), headers={"Title": "Quinta El Florido", "Priority": "high"})
        urllib.request.urlopen(req, timeout=30); return True
    except Exception as e:
        print("aviso ntfy falló:", type(e).__name__); return False
def aviso_whatsapp(texto):
    """Aviso a Juan: app ntfy y, si algún día hay CALLMEBOT_KEY, también WhatsApp."""
    ok_n = aviso_ntfy(texto)
    k = os.environ.get("CALLMEBOT_KEY", "").strip()
    if not k: return ok_n
    try:
        urllib.request.urlopen("https://api.callmebot.com/whatsapp.php?" + urllib.parse.urlencode(
            {"phone": "+5491138777015", "text": texto, "apikey": k}), timeout=30); return True
    except Exception as e:
        print("aviso whatsapp falló:", type(e).__name__); return False
def registrar_sena(marca, usuario, pid, msgs):
    p = [x.strip() for x in marca.split("|")]
    quinta = p[0].lower() if p else "?"; fechas = [f.strip() for f in (p[1] if len(p) > 1 else "").split(",") if re.match(r"\d{4}-\d{2}-\d{2}$", f.strip())]
    monto = p[2] if len(p) > 2 else "?"; nombre = p[3] if len(p) > 3 else "-"
    adj = []
    for m in msgs[:3]:
        try: atts = (get(m["id"], fields="attachments").get("attachments") or {}).get("data") or []
        except Exception: atts = []
        for a in atts:
            u = (a.get("image_data") or {}).get("url") or (a.get("file_url")) or ""
            if u: adj.append(u)
    senas = leer_cifrado("senas.enc.json")
    senas.append({"cuando": ahora.strftime("%Y-%m-%d %H:%M"), "usuario": usuario, "pid": pid, "quinta": quinta,
                  "fechas": fechas, "monto": monto, "nombre": nombre, "comprobante": adj, "estado": "a confirmar"})
    cifrar_guardar("senas.enc.json", senas)
    q = leer("quinta.json", {}); cal = q.setdefault("calendario", [])
    for f in fechas:
        if not any(c["fecha"] == f and c["quinta"] == quinta for c in cal):
            cal.append({"fecha": f, "quinta": quinta, "estado": "señado"})
    cal.sort(key=lambda c: (c["fecha"], c["quinta"]))
    json.dump(q, open(os.path.join(AQUI, "quinta.json"), "w"), ensure_ascii=False, indent=1)
    aviso_whatsapp(f"💰 Seña recibida en Instagram\n{'Casa' if quinta == 'casa' else 'Quinta de día'}: {', '.join(fechas)}\nRevisá la cuenta y avisale a Claude si llegó. El día quedó bloqueado como señado.")

RECORDATORIO = """
TAREA ESPECIAL: esta charla quedó sin respuesta del cliente hace casi un día. Decidí si es un cliente TIBIO: alguien que mostró interés real
(preguntó precio para una fecha, dijo cuántos son, pidió fotos o disponibilidad) pero no avanzó ni dijo que no.
NO es tibio si: ya reservó o señó, dijo que no / que lo piensa con otro lugar y cerró, solo agradeció una mención, fue un saludo suelto,
pidió algo que no tenemos (más de 20 personas, fecha ocupada sin alternativa), o ya le mandamos un recordatorio antes.
Respondé SOLO un JSON en una línea, sin nada más:
{"tibio": true/false, "quinta": "dia|casa|?", "fecha": "AAAA-MM-DD o texto corto o ?", "personas": "número o ?", "resumen": "máx 12 palabras de qué buscaba",
 "mensaje": "recordatorio o null"}
El "mensaje" (solo si es tibio Y la fecha que buscaba sigue libre según el calendario, o si no había dicho fecha): UN mensaje corto y amable,
estilo chat como escribe Juan (sin ¡ ni ¿ de apertura), que retome lo que buscaba y deje la puerta abierta, sin presionar ni apurar.
Ej: "Hola! Te quedó alguna duda con lo de la quinta? El sábado 12 sigue libre por ahora, cualquier cosa avisame". Si la fecha ya se ocupó, "mensaje": null.
"""
def json_de(texto):
    m = re.search(r"\{.*\}", texto or "", re.S)
    try: return json.loads(m.group(0)) if m else None
    except Exception: return None
_TIBIOS = None; _TIBIOS_CAMBIO = False
def tibios():
    global _TIBIOS
    if _TIBIOS is None:
        try: _TIBIOS = leer_cifrado("tibios.enc.json") or []
        except Exception: _TIBIOS = []
    return _TIBIOS
def guardar_tibios():
    if _TIBIOS is None or not _TIBIOS_CAMBIO: return
    corte = (ahora - datetime.timedelta(days=21)).strftime("%Y-%m-%d")
    cifrar_guardar("tibios.enc.json", [t for t in _TIBIOS if t.get("cuando", "") >= corte])

_PPD = None
def precio_de(f):
    """Precio de lista de ese día según la tabla cifrada (sin feriados: si es feriado, vale el de finde)."""
    global _PPD
    try:
        if _PPD is None: _PPD = (precios() or {}).get("precio_por_dia") or {}
        if not _PPD: return ""
        wd = f.weekday()
        fer = set(leer("quinta.json", {}).get("feriados", {}).get("fechas", []))
        es_fer = f.isoformat() in fer
        finde_largo = wd == 4 and ((f + datetime.timedelta(days=3)).isoformat() in fer)
        if es_fer: wd = 5  # feriado = precio de finde
        if "desde_enero_2027" in _PPD:   # una sola lista para todas las fechas
            t = _PPD["desde_enero_2027"]
            dd = t["dia"]
            if "sábado o domingo" in dd:   # desde 28/11: vie y feriados 180, sáb y dom 185
                dia = dd["sábado o domingo"] if f.weekday() >= 5 else dd["viernes y feriados"] if (es_fer or f.weekday() == 4) else dd["lunes a jueves"]
            else:
                dia = dd["lunes a jueves"] if wd <= 3 else dd["viernes, sábado, domingo y feriado"]
            if f >= datetime.date(2027, 1, 1):   # precios de quinta de día desde enero 2027
                d27 = dd.get("sábado, domingo y feriado DESDE EL 1/1/2027")
                l27 = dd.get("lunes a jueves DESDE EL 1/1/2027")
                if d27 and (es_fer or f.weekday() >= 5): dia = d27
                elif l27 and f.weekday() <= 3: dia = l27
            if datetime.date(2027, 1, 1) <= f <= datetime.date(2027, 1, 31):   # lo dijo Juan el 27/12 y lo confirmó el 1/1: enero quinta de día
                dia = "$195.000" if (es_fer or f.weekday() >= 5) else "$175.000" if f.weekday() == 4 else "$150.000"
            tc = t["casa"]
            fer_c = tc.get("feriados") or tc.get("viernes y feriados")
            vie_c = tc.get("viernes") or tc.get("viernes y feriados")
            casa = (fer_c if (es_fer and f.weekday() <= 4) else vie_c if wd == 4 else tc["lunes a jueves"] if wd <= 3
                    else t["casa"]["sábado o domingo (un solo día)"] + " (sáb+dom juntos con noche: " + t["casa"]["sábado + domingo juntos con noche"] + ")")
            if f >= datetime.date(2027, 1, 1):   # precios de la casa desde enero 2027
                lc = tc.get("lunes a jueves DESDE EL 1/1/2027"); fc = tc.get("feriados DESDE EL 1/1/2027")
                if fc and es_fer and f.weekday() <= 4: casa = fc
                elif lc and not es_fer and f.weekday() <= 3: casa = lc
        else:
            dia = _PPD["dia"]["lunes a jueves"] if wd <= 3 else _PPD["dia"]["viernes, sábado, domingo y feriado"]
            casa = _PPD["casa"]["lunes a viernes"] if wd <= 4 and not finde_largo else _PPD["casa"]["sábado, domingo, feriado y viernes de finde largo"]
        esp = (_PPD.get("especiales") or {}).get(f.isoformat(), {})
        casa = esp.get("casa", casa); dia = esp.get("dia", dia)
        return f" [{'FERIADO, ' if es_fer else ''}de día {dia} / casa {casa}]"
    except Exception:
        return ""

def fechas_mencionadas(textos):
    """Pasa a fechas con día de la semana lo que el cliente escribió (ej "1/2 al 7/2"), para que el bot calcule bien."""
    hoy = ahora.date(); out = []
    def a_fecha(d, m):
        try:
            f = datetime.date(hoy.year, m, d)
            return f if f >= hoy - datetime.timedelta(days=1) else datetime.date(hoy.year + 1, m, d)
        except ValueError: return None
    MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    def palabras(t):
        # "15 de enero" / "del 10 al 12 de febrero" -> formato 15/1, 10/2 al 12/2
        t = re.sub(r"(\d{1,2})\s*(al|a|-)\s*(\d{1,2})\s+de\s+(" + "|".join(MESES) + r")",
                   lambda m: f"{m[1]}/{MESES.index(m[4]) + 1} al {m[3]}/{MESES.index(m[4]) + 1}", t, flags=re.I)
        return re.sub(r"(\d{1,2})\s+de\s+(" + "|".join(MESES) + r")", lambda m: f"{m[1]}/{MESES.index(m[2].lower()) + 1}", t, flags=re.I)
    for t in textos:
        t = palabras((t or "").lower())
        for a, b in re.findall(r"(\d{1,2}\s*/\s*\d{1,2})(?:\s*(?:al|a|hasta el|-)\s*(\d{1,2}\s*/\s*\d{1,2}))?", t or ""):
            d1, m1 = [int(x) for x in a.replace(" ", "").split("/")]
            f1 = a_fecha(d1, m1)
            if not f1: continue
            f2 = None
            if b:
                d2, m2 = [int(x) for x in b.replace(" ", "").split("/")]; f2 = a_fecha(d2, m2)
            dias = [f1] if not f2 or not (0 <= (f2 - f1).days <= 31) else [f1 + datetime.timedelta(days=i) for i in range((f2 - f1).days + 1)]
            if not f2 and re.search(r"\bfinde|fin de semana|feriado", t):
                # "el finde del 8": todo el finde largo (sábado, domingo y feriados pegados)
                fer = set(leer("quinta.json", {}).get("feriados", {}).get("fechas", []))
                libre = lambda x: x.weekday() >= 5 or x.isoformat() in fer
                if libre(f1) or f1.weekday() == 4:
                    a = b2 = f1
                    while libre(a - datetime.timedelta(days=1)) or (a - datetime.timedelta(days=1)).weekday() == 4 and libre(a): a -= datetime.timedelta(days=1)
                    while libre(b2 + datetime.timedelta(days=1)): b2 += datetime.timedelta(days=1)
                    if (b2 - a).days <= 6: dias = [a + datetime.timedelta(days=i) for i in range((b2 - a).days + 1)]
            for f in dias:
                txt = f"{f.strftime('%d/%m/%Y')} {DIAS[f.weekday()]}" + precio_de(f)
                if txt not in out: out.append(txt)
    return out[:40]

try:
    _h = json.load(open(os.path.join(AQUI, "historia_activa.json")))
    HIST_OFERTA = _h.get("oferta") or "la quinta"
    # Si la promo de la historia ya venció, se da de baja sola
    if _h.get("vence") and _h["vence"] < datetime.datetime.now(AR).date().isoformat():
        HIST_OFERTA = "la quinta (la promo de esa historia ya venció: no la ofrezcas, pasale las fechas libres de ahora)"
except Exception: HIST_OFERTA = "la quinta"
# Qué historia respondió: id de IG -> oferta de esa historia (para no mezclar promos)
HIST_POR_ID = {}
try:
    _of = json.load(open(os.path.join(AQUI, "historias_ofertas.json")))
    _hechos = json.load(open(os.path.join(AQUI, "..", "publicador", "cola.hechos.json")))
    for _k, _v in _hechos.items():
        if _k in _of and (_v or {}).get("ig_media_id"): HIST_POR_ID[str(_v["ig_media_id"])] = _of[_k]
except Exception: pass
def oferta_historia(m):
    rt = (m.get("story") or {}).get("reply_to") or {}
    return HIST_POR_ID.get(str(rt.get("id") or ""), HIST_OFERTA)
ETIQUETAS_RESP = ["Gracias por sumarte! 🍀 Suerte en el sorteo", "Anotados! 🙌 Mucha suerte", "Vamos que llegamos a los 20 mil! 💪 Suerte", "Sumado! 🔥 Que te toque", "Gracias por etiquetar! 🍀 Mucha suerte"]
COMENTARIO = """

AHORA NO ES UN DM: es un COMENTARIO público en una publicación nuestra. Respondé UNA línea corta (máximo 15 palabras), con humor y buena onda, en rioplatense, sin signos de apertura. Si el comentario es un chiste o etiqueta a alguien, seguile el juego. Si pregunta precio, fecha, info o promo: respondé algo atractivo que lo lleve a leer el privado, variando la frase, ej: "Te mandamos por privado precios y fechas libres 👀 fijate en tus mensajes 📩", "Te escribimos al privado con las promos de esta semana 🔥", "Ya te llega por privado, mirá que hay fechas lindas libres 😉". Nunca nombres el WhatsApp en público. PROHIBIDO dar precios, montos o 'mil' en comentarios públicos (aunque los pidan): el precio va SOLO por privado. Nunca alias en comentarios. Si es spam, ofensivo, de otra quinta o solo un emoji suelto que no amerita, respondé NADA."""

USO = {"in": 0, "out": 0, "cache_w": 0, "cache_r": 0, "llamadas": 0}
USO_TIPO = {}   # gasto por tipo de tarea: dm, recordatorio, retomada, comentario
PRECIO_IN, PRECIO_OUT, PRECIO_CW, PRECIO_CR = 0.10, 0.50, 0.125, 0.01   # US$ por millón (Haiku 5.5, prompts < 100K)

def claude(sistema, charla, tipo="dm", extra=""):
    texto = f"Hora actual: {datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime('%H:%M')}\nCharla con el cliente (de más vieja a más nueva):\n" + "\n".join(
        f"[{m['hora']}] {'NOSOTROS' if m['de'] == 'nosotros' else ('DATO DEL SISTEMA' if m['de'] == 'sistema' else 'CLIENTE')}: {m['texto']}" for m in charla)
    body = json.dumps({"model": MODELO, "max_tokens": 3000,
                       "system": [{"type": "text", "text": sistema, "cache_control": {"type": "ephemeral"}}]
                                 + ([{"type": "text", "text": extra}] if extra else []),
                       "messages": [{"role": "user", "content": texto}]}).encode()
    r = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST", headers={
        "x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    u = d.get("usage") or {}
    USO["in"] += u.get("input_tokens", 0); USO["cache_w"] += u.get("cache_creation_input_tokens", 0)
    USO["cache_r"] += u.get("cache_read_input_tokens", 0); USO["out"] += u.get("output_tokens", 0); USO["llamadas"] += 1
    usd = (u.get("input_tokens", 0) * PRECIO_IN + u.get("output_tokens", 0) * PRECIO_OUT
           + u.get("cache_creation_input_tokens", 0) * PRECIO_CW + u.get("cache_read_input_tokens", 0) * PRECIO_CR) / 1e6
    t = USO_TIPO.setdefault(tipo, {"llamadas": 0, "usd": 0.0}); t["llamadas"] += 1; t["usd"] += usd
    global DIAG
    DIAG = {"stop": d.get("stop_reason"), "tipos": [b.get("type") for b in d.get("content", [])],
            "largo": sum(len(b.get("text", "")) for b in d.get("content", []))}
    return "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text").strip()

def main():
    if not T or not KEY:
        print("falta IG_TOKEN o ANTHROPIC_API_KEY"); return
    log = leer("rapido.log.json", {"dias": {}, "ultimo": {}})
    hoy = ahora.strftime("%Y-%m-%d")
    log["dias"] = {k: v for k, v in log.get("dias", {}).items() if k >= (ahora - datetime.timedelta(days=30)).strftime("%Y-%m-%d")}
    _pz = log.get("pausa_ig_hasta")
    if _pz and datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") < _pz:
        print("pausa por límite de Instagram hasta", _pz, "UTC"); return   # no consultar nada: así el límite se libera
    usados = log["dias"].get(hoy, {}).get("enviados", 0)
    if usados >= TOPE_DIA:
        print("tope diario alcanzado"); return
    lib = os.path.join(AQUI, "liberar.json")
    if os.path.exists(lib):
        # pedido manual: volver a procesar estas charlas (quedaron marcadas sin respuesta)
        for k in json.load(open(lib)): log["ultimo"].pop(k, None)
        os.remove(lib)
    # 30/11: charlas que quedaron sin respuesta por el tope de tokens bajo; se reprocesan una sola vez
    for _c in ['4f941eba994e', 'b6b2fc8eee53', '242f18288eec', '440ea30a5cb8', 'e2f5836a5777']:
        if _c not in log.setdefault("reprocesados", []):
            log["ultimo"].pop(_c, None); log["reprocesados"].append(_c)
    pendientes_bot = {x.get("para_id") for x in leer("responder.json", []) if x.get("estado") == "pendiente"}
    # 1/1/2027: solicitudes marcadas como vistas mientras Instagram nos frenaba nunca se contestaron. Se revisan de nuevo una vez.
    if not log.get("solicitudes_reset_0101"):
        log["solicitudes_upd"] = {}; log["solicitudes_ts"] = "2000-01-01T00:00:00+0000"; log["solicitudes_reset_0101"] = True
    convs = get(f"{IG}/conversations", platform="instagram", limit=50,
                fields="id,updated_time,participants,messages.limit(12){id,from,message,created_time,story}").get("data", [])
    # Solicitudes de mensaje (gente que no nos sigue): probar la carpeta "other"; si la API no la acepta, se ignora.
    try:
        _ids = {c["id"] for c in convs}
        for _f in ("other", "pending"):
            if (ahora - fecha(log.get("solicitudes_ts", "2000-01-01T00:00:00+0000"))).total_seconds() < 600: break
            try:
                # liviano primero (la consulta completa daba TimeoutError): ids y fecha, después los mensajes de cada una
                lista = json.load(urllib.request.urlopen(f"{API}/{IG}/conversations?" + urllib.parse.urlencode(
                    {"platform": "instagram", "folder": _f, "limit": 20, "fields": "id,updated_time", "access_token": T}), timeout=60)).get("data", [])
                log.setdefault("solicitudes_ok", {})[_f] = f"{hoy} {len(lista)}"
                vistos = log.setdefault("solicitudes_upd", {})
                for c0 in lista:
                    # solo bajar el detalle si la charla cambió desde la última vez (cada consulta cuenta para el límite de Instagram)
                    if c0["id"] in _ids or (ahora - fecha(c0["updated_time"])).total_seconds() > 26 * 3600: continue
                    if vistos.get(c0["id"]) == c0["updated_time"]: continue
                    vistos[c0["id"]] = c0["updated_time"]
                    c = get(c0["id"], fields="id,updated_time,participants,messages.limit(12){id,from,message,created_time,story}")
                    convs.append(c); _ids.add(c["id"]); log.setdefault("solicitudes_vistas", {})[hoy] = log.get("solicitudes_vistas", {}).get(hoy, 0) + 1
                log.pop("solicitudes_error", None)
            except Exception as e:
                log["solicitudes_error"] = f"{_f}: {type(e).__name__} {getattr(e, 'code', '')}"; print("solicitudes", log["solicitudes_error"])
        if (ahora - fecha(log.get("solicitudes_ts", "2000-01-01T00:00:00+0000"))).total_seconds() >= 600:
            log["solicitudes_ts"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")
        _ut = sorted([c.get("updated_time", "") for c in convs])
        print("charlas", len(convs), "solicitudes", log.get("solicitudes_vistas", {}).get(hoy, 0), "mas_nueva", _ut[-1] if _ut else "", "mas_vieja", _ut[0] if _ut else "")
    except Exception:
        pass
    # Charlas que Juan atiende a mano: el agente no les contesta nada (silenciados.json, lista de usuarios)
    _sil = set(leer("silenciados.json", []))
    convs = [c for c in convs if not any(hashlib.sha256((pp.get("username") or "").encode()).hexdigest()[:16] in _sil for pp in (c.get("participants") or {}).get("data", []))]
    if os.path.exists(os.path.join(AQUI, "avisos.prueba")) and not log.get("prueba_ntfy_ok"):
        if aviso_ntfy("✅ Prueba: los avisos de María (consultas para vos) te van a llegar acá."): log["prueba_ntfy_ok"] = True
    mf = os.path.join(AQUI, "mandar_fotos.json")
    if os.path.exists(mf):
        # pedido manual de Juan: mandar texto + fotos a un cliente por usuario. Se anota en el log para no repetir nunca.
        hechos = log.setdefault("fotos_manual_hechos", [])
        for ped in json.load(open(mf)):
            clave_p = hashlib.sha256(json.dumps(ped, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
            if clave_p in hechos: continue
            if ped.get("pid"):
                pid = str(ped["pid"])   # pedido por id (sin usuario en claro: el repo es público)
            else:
                _h = lambda u: hashlib.sha256((u or "").encode()).hexdigest()[:16]
                _ok = lambda pp: (ped.get("usuario") and pp.get("username") == ped.get("usuario")) or (ped.get("usuario_h") and _h(pp.get("username")) == ped["usuario_h"])
                c = next((c for c in convs for pp in (c.get("participants") or {}).get("data", []) if _ok(pp)), None)
                if not c: continue
                pid = next(pp["id"] for pp in c["participants"]["data"] if _ok(pp))
            hechos.append(clave_p)   # se marca antes de mandar: ante un error no se reintenta en loop
            try:
                if ped.get("texto"):
                    try: post(f"{IG}/messages", recipient=json.dumps({"id": pid}), message=json.dumps({"text": ped["texto"][:950]}))
                    except urllib.error.HTTPError:
                        # fuera de las 24 h: Instagram deja que una persona responda hasta 7 días con la etiqueta HUMAN_AGENT
                        post(f"{IG}/messages", recipient=json.dumps({"id": pid}), message=json.dumps({"text": ped["texto"][:950]}),
                             messaging_type="MESSAGE_TAG", tag="HUMAN_AGENT")
                    log.setdefault("manual_ok", []).append(clave_p)
                urls = ped.get("urls") or FOTOS.get(ped.get("cual", "casa"), [])
                for f in urls:
                    post(f"{IG}/messages", recipient=json.dumps({"id": pid}),
                         message=json.dumps({"attachment": {"type": "video" if f.endswith(".mp4") else "image", "payload": {"url": f if f.startswith("http") else BASE_FOTOS + f}}}))
                log.setdefault("fotos_manual", []).append({"n": len(urls), "hora": ahora.strftime("%d/%m %H:%M")})
            except urllib.error.HTTPError as e:
                log["ultimo_error"] = f"fotos manual {e.code}"
                if e.code in (403, 429) and clave_p not in log.get("manual_ok", []):
                    hechos.remove(clave_p); break   # límite de pedidos de Instagram: se reintenta en la próxima vuelta
                log.setdefault("manual_fail", []).append(clave_p)
    if os.path.exists(os.path.join(AQUI, "diag.trigger")):
        # Foto cifrada de las últimas charlas para revisar a mano (repo público: va cifrado con la clave de precios).
        foto = []
        for c in convs[:50]:
            cl = next((p for p in (c.get("participants") or {}).get("data", []) if p.get("username") != YO), {})
            foto.append({"usuario": cl.get("username"), "id": cl.get("id"), "charla": [
                {"de": "nos" if (m.get("from") or {}).get("username") == YO else "cli", "t": m.get("message") or "[adj]",
                 "h": fecha(m["created_time"]).strftime("%d/%m %H:%M")} for m in reversed((c.get("messages") or {}).get("data", [])[:25])]})
        # seguidores de quienes escribieron en los últimos 2 días (paginando las conversaciones)
        buscar = [u.strip() for u in open(os.path.join(AQUI, "diag.trigger")).read().split() if u.strip()]
        segs = []; pag = get(f"{IG}/conversations", platform="instagram", limit=50, fields="updated_time,participants,messages.limit(20){from,message,created_time}")
        for _ in range(6):
            for c in pag.get("data", []):
                if (ahora - fecha(c["updated_time"])).total_seconds() > 7 * 86400 or len(segs) >= 40: break
                cl = next((p for p in (c.get("participants") or {}).get("data", []) if p.get("username") != YO), {})
                _txt = " ".join((m.get("message") or "") for m in (c.get("messages") or {}).get("data", [])).lower()
                if cl.get("username") in buscar or any(b.lower().startswith("txt:") and b[4:].lower() in (_txt + " " + (cl.get("username") or "").lower()) for b in buscar):
                    foto.append({"usuario": cl.get("username"), "buscado": True, "charla": [
                        {"de": "nos" if (m.get("from") or {}).get("username") == YO else "cli", "t": m.get("message") or "[adj]",
                         "h": fecha(m["created_time"]).strftime("%d/%m %H:%M")} for m in reversed((c.get("messages") or {}).get("data", []))]})
                if not buscar: pass
                else: continue
                if len(segs) >= 40: break
                try:
                    pr = get(cl["id"], fields="username,name,follower_count,is_verified_user,is_user_follow_business")
                    segs.append({k: pr.get(k) for k in ("username", "name", "follower_count", "is_verified_user", "is_user_follow_business")})
                except Exception as e:
                    segs.append({"username": cl.get("username"), "error": type(e).__name__})
            else:
                nxt = (pag.get("paging") or {}).get("next")
                if not nxt: break
                pag = json.load(urllib.request.urlopen(nxt, timeout=30)); continue
            break
        foto = {"charlas": foto, "seguidores": segs}
        kk = clave_de("diag"); iv = os.urandom(12)
        log["diag_cifrado"] = {"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(
            AESGCM(kk).encrypt(iv, json.dumps(foto, ensure_ascii=False).encode(), None)).decode(), "hora": ahora.strftime("%H:%M")}
    sistema = None; enviados = nadas = errores = recordados = retomadas = 0; motivos = {}
    def salto(m): motivos[m] = motivos.get(m, 0) + 1
    def limpiar(t):
        """Saca las marcas internas (JUAN:/FOTOS:/SENA:) de cualquier línea: nunca le llegan al cliente."""
        return re.sub(r"^[ \t]*\**(JUAN|FOTOS|SENA):.*$\n?", "", t or "", flags=re.M | re.I).strip()
    for c in convs:
        if (ahora - fecha(c["updated_time"])).total_seconds() > VENTANA_HS * 3600: salto("vieja"); continue
        msgs = (c.get("messages") or {}).get("data", [])   # el primero es el más nuevo
        if not msgs: continue
        ult = next((m for m in msgs if not ((m.get("from") or {}).get("username") == YO and es_auto(m.get("message") or ""))), None)
        if ult and (ult.get("from") or {}).get("username") == YO:
            # ya respondimos: ¿toca recordatorio a un cliente tibio?
            cli_msg = next((m for m in msgs if (m.get("from") or {}).get("username") != YO), None)
            cliente = next((p for p in (c.get("participants") or {}).get("data", []) if p.get("username") != YO), {})
            pid = cliente.get("id")
            # Si le dijimos "lo consulto" y el precio se podía calcular, retomamos una sola vez con la respuesta.
            nuestro = (ult.get("message") or "").lower()
            clave_x = hashlib.sha256(f"{pid}|{ult.get('id')}".encode()).hexdigest()[:12] if pid else ""
            if (pid and cli_msg and retomadas < 2 and any(f in nuestro for f in ("lo consulto", "lo consultamos", "consultarlo", "lo veo con juan", "lo chequeo con juan"))
                    and clave_x not in log.setdefault("rehechos", {})
                    and (ahora - fecha(ult["created_time"])).total_seconds() < 6 * 3600
                    and (ahora - fecha(cli_msg["created_time"])).total_seconds() < 23 * 3600
                    and not any(t in (m.get("message") or "") for m in msgs for t in NO_CLIENTE)):
                log["rehechos"][clave_x] = hoy; retomadas += 1
                charla = [{"de": "nosotros" if (m.get("from") or {}).get("username") == YO else "cliente",
                           "texto": m.get("message") or "[adjunto/audio/foto]",
                           "hora": fecha(m["created_time"]).strftime("%d/%m %H:%M")} for m in reversed(msgs)]
                fm = fechas_mencionadas([x["texto"] for x in charla if x["de"] == "cliente"][-4:])
                nota = ("Nuestro último mensaje dijo que lo consultábamos. Si el precio o el dato se puede sacar de la tabla y el calendario, "
                        "escribí ahora el mensaje de seguimiento: arrancá natural (ej: 'Ya lo tengo:'), dá solo el total (sin detalle día por día), "
                        "la capacidad si aplica y cerrá con 'Querés que te aparte esas fechas?'. Máximo 3 líneas, sin disculpas ni presión. "
                        "Si de verdad falta un dato que no está, respondé NADA.")
                if fm: nota += " FECHAS QUE MENCIONÓ EL CLIENTE (con día de la semana): " + ", ".join(fm)
                charla.append({"de": "sistema", "texto": nota, "hora": ""})
                try:
                    sistema = sistema or instrucciones()
                    resp = limpiar(claude(sistema, charla, "retomada"))
                    if resp and not resp.strip().upper().startswith("NADA"):
                        post(f"{IG}/messages", recipient=json.dumps({"id": pid}), message=json.dumps({"text": resp[:950]}))
                        enviados += 1; salto("retomada")
                    else: salto("retomada_nada")
                except Exception as e:
                    print("error retomar:", type(e).__name__); salto("retomada_error")
                continue
            if (cli_msg and pid and recordados < RECORDAR_POR_VUELTA
                    and RECORDAR_HS[0] * 3600 <= (ahora - fecha(cli_msg["created_time"])).total_seconds() <= RECORDAR_HS[1] * 3600
                    and hashlib.sha256(pid.encode()).hexdigest()[:12] not in log.setdefault("recordados", {})
                    and not any(t in (m.get("message") or "") for m in msgs for t in NO_CLIENTE)):
                clave_r = hashlib.sha256(pid.encode()).hexdigest()[:12]
                log["recordados"][clave_r] = hoy; recordados += 1
                charla = [{"de": "nosotros" if (m.get("from") or {}).get("username") == YO else "cliente",
                           "texto": m.get("message") or "[adjunto/audio/foto]",
                           "hora": fecha(m["created_time"]).strftime("%d/%m %H:%M")} for m in reversed(msgs)]
                try:
                    sistema = sistema or instrucciones()
                    j = json_de(claude(sistema, charla, "recordatorio", RECORDATORIO)) or {}
                except Exception as e:
                    print("error recordatorio:", type(e).__name__); j = {}
                if j.get("tibio"):
                    global _TIBIOS_CAMBIO; _TIBIOS_CAMBIO = True
                    usuario = cliente.get("username", "?")
                    t = next((x for x in tibios() if x.get("usuario") == usuario), None)
                    if not t:
                        t = {"usuario": usuario}; tibios().append(t)
                    t.update({"cuando": hoy, "quinta": j.get("quinta", "?"), "fecha": j.get("fecha", "?"), "personas": j.get("personas", "?"),
                              "resumen": j.get("resumen", ""), "estado": "sin respuesta", "recordatorio": bool(j.get("mensaje"))})
                    if j.get("mensaje"): j["mensaje"] = limpiar(str(j["mensaje"]))
                    if j.get("mensaje"):
                        try:
                            post(f"{IG}/messages", recipient=json.dumps({"id": pid}), message=json.dumps({"text": str(j["mensaje"])[:600]}))
                            log.setdefault("recordatorios", {}); log["recordatorios"][hoy] = log["recordatorios"].get(hoy, 0) + 1
                        except urllib.error.HTTPError as e:
                            print("error recordatorio ig:", e.code); t["recordatorio"] = False
                    salto("tibio")
                else:
                    salto("no_tibio")
            else:
                salto("ya_respondida")
            continue
        if not ult: salto("ya_respondida"); continue
        edad = (ahora - fecha(ult["created_time"])).total_seconds()
        if edad < ESPERA_SEG or edad > VENTANA_HS * 3600: salto("espera"); continue
        # Si lo último es solo un saludo ("Buenas tardes!"), esperar más: casi siempre está escribiendo la consulta (13/12 Noelia).
        if edad < 150 and re.fullmatch(r"\W*(hola+|buen[oa]s?( d[ií]as| tardes| noches)?|qu[eé] tal|holis)\W*", (ult.get("message") or "").strip().lower()): salto("espera_saludo"); continue
        if any(t in (m.get("message") or "") for m in msgs for t in NO_CLIENTE): salto("prospeccion"); continue   # prospección, no cliente
        cliente = next((p for p in (c.get("participants") or {}).get("data", []) if p.get("username") != YO), {})
        pid = cliente.get("id")
        if not pid: salto("sin_id"); continue   # (antes se salteaba si el bot de 3 h tenía algo preparado; ese bot ya no manda si respondimos)
        h = hashlib.sha256(f"{pid}|{ult['id']}".encode()).hexdigest()[:16]
        if h in log["ultimo"].values(): salto("ya_procesada"); continue                                        # ese mensaje ya lo procesamos
        charla = [{"de": "nosotros" if (m.get("from") or {}).get("username") == YO else "cliente",
                   "texto": (("[RESPONDIÓ A NUESTRA HISTORIA: " + oferta_historia(m) + "] ") if ((m.get("story") or {}).get("reply_to") and (m.get("from") or {}).get("username") != YO) else "") + (m.get("message") or ("[NOS MENCIONÓ EN SU HISTORIA]" if (m.get("story") or {}).get("mention") else "[adjunto/audio/foto]")),
                   "hora": fecha(m["created_time"]).strftime("%d/%m %H:%M")} for m in reversed(msgs)]
        fm = fechas_mencionadas([c["texto"] for c in charla if c["de"] == "cliente"][-4:])
        if fm:
            if re.search(r"leyla|gimenez|giménez", (cliente.get("username") or "") + " " + (cliente.get("name") or ""), re.I):
                charla = charla + [{"de": "sistema", "texto": "CLIENTA VIP (lo pidió Juan): Leyla Giménez. Tratala con preferencia: muy cálida y atenta, respuesta completa, ofrecele primero las mejores fechas libres y decile que Juan la tiene en cuenta como clienta especial. No inventes descuentos: si pide algo especial (precio, horario, fecha ocupada), decile que se lo consultás a Juan ya mismo y poné la marca JUAN: con el pedido.", "hora": ""}]
            charla = charla + [{"de": "sistema", "texto": "FECHAS QUE MENCIONÓ EL CLIENTE con día de la semana y PRECIO DE LISTA de cada una (usá ESTOS precios, no otros, salvo que en esta charla ya le hayamos pasado otro precio para esa misma fecha): " + ", ".join(fm), "hora": ""}]
            if any(re.search(r"\b0?[4-8]/0?1\b", x) for x in fm) or re.search(r"\b4 al 8\b|del 4\b.*\b8\b", " ".join(c["texto"] for c in charla if c["de"] == "cliente")[-400:]):
                charla = charla + [{"de": "sistema", "texto": "LA CASA DEL 4 AL 8 DE ENERO 2027 YA ESTÁ RESERVADA (lo dijo Juan el 26/12). No la ofrezcas más para esas fechas, aunque antes le hayamos pasado precio: decile con amabilidad que se reservó y ofrecele las otras fechas libres de la casa o la quinta para pasar el día.", "hora": ""}]
        nuestros = [c["texto"].lower() for c in charla if c["de"] == "nosotros"][-4:]
        if any(re.search(r"apart|reserv|te la (dejo|guardo)", t) and "?" in t for t in nuestros):
            charla = charla + [{"de": "sistema", "texto": "YA LE PREGUNTAMOS si quería apartar/reservar. NO lo vuelvas a preguntar ni cierres con otra pregunta de reserva: respondé solo lo que pregunta, corto y amable. Si quiere reservar, lo va a decir.", "hora": ""}]
        t_v = next((x for x in tibios() if x.get("usuario") == cliente.get("username")), None)
        if t_v and t_v.get("estado") != "volvió":
            t_v["estado"] = "volvió"; globals()["_TIBIOS_CAMBIO"] = True
        try:
            sistema = sistema or instrucciones()
            resp = claude(sistema, charla)
        except urllib.error.HTTPError as e:
            try: det = json.loads(e.read().decode()).get("error", {}); det = f"{det.get('type')} {det.get('message','')[:120]}"
            except Exception: det = ""
            errores += 1; print("error claude:", e.code, det); log["ultimo_error"] = f"claude {e.code} {det}"[:200]; break
        except Exception as e:
            errores += 1; print("error claude:", type(e).__name__); break
        clave = hashlib.sha256(pid.encode()).hexdigest()[:12]
        log["ultimo"][clave] = h
        if not resp or resp.strip().upper().startswith("NADA"):
            nadas += 1; log["diag_nada"] = DIAG; continue
        try:
            ms = re.search(r"^[ \t]*\**SENA:\**\s*(.+?)[ \t]*$", resp, re.M)
            if ms:
                resp = re.sub(r"^[ \t]*\**SENA:.*$\n?", "", resp, flags=re.M).strip()
                try: registrar_sena(ms.group(1), cliente.get("username", "?"), pid, msgs); log.setdefault("senas", 0); log["senas"] += 1
                except Exception as e: print("error seña:", type(e).__name__); log["ultimo_error"] = "seña " + type(e).__name__
            # La marca JUAN: puede venir en cualquier línea (antes o después de FOTOS:). Se saca siempre: nunca le llega al cliente.
            mj = re.search(r"^[ \t]*\**JUAN:\**\s*(.+?)[ \t]*$", resp, re.M)
            if mj:
                resp = re.sub(r"^[ \t]*\**JUAN:.*$\n?", "", resp, flags=re.M).strip()
                ok = aviso_whatsapp(f"❓ Consulta para vos en Instagram\n{mj.group(1)[:300]}\nEs el chat más reciente. Respondele por IG o pasale la respuesta a Claude.")
                log.setdefault("avisos_juan", {}); log["avisos_juan"][hoy] = log["avisos_juan"].get(hoy, 0) + 1
                if not ok: log["ultimo_error"] = "aviso a Juan no salió (falta CALLMEBOT_KEY?)"
            m = re.search(r"^[ \t]*FOTOS:\s*(dia|casa|ambas|interior|otra24|otra)[ \t]*$", resp, re.I | re.M)
            cuales = []
            if m:
                k = m.group(1).lower(); resp = re.sub(r"^[ \t]*FOTOS:.*$\n?", "", resp, flags=re.I | re.M).strip()
                cuales = OTRA if k == "otra" else ["reel-vecino-24-25.mp4"] if k == "otra24" else (FOTOS["dia"][:3] + FOTOS["casa"][:2] + FOTOS["interior"]) if k == "ambas" else (FOTOS["casa"][:2] + FOTOS["interior"]) if k == "casa" else list(FOTOS[k])
                if k in ("dia", "ambas"): cuales.append("video-dia-emi.mp4")   # video original de la quinta de día (pedido de Juan 21/12)
            # Antes de mandar: si el cliente escribió algo nuevo mientras pensábamos, no mandar; se rehace con todo en la próxima vuelta.
            try:
                _nuevo = next((m for m in (get(c["id"], fields="messages.limit(5){id,from}").get("messages") or {}).get("data", [])
                               if (m.get("from") or {}).get("username") != YO), None)
            except Exception:
                _nuevo = None
            if _nuevo and _nuevo.get("id") != ult.get("id"):
                log["ultimo"].pop(clave, None); salto("mensaje_nuevo_rehacer"); continue
            resp = limpiar(resp)
            if not resp: salto("vacio_tras_limpiar"); continue
            post(f"{IG}/messages", recipient=json.dumps({"id": pid}), message=json.dumps({"text": resp[:950]}))
            enviados += 1
            _pp = log.setdefault("personas", {}); _hp = hashlib.sha256(pid.encode()).hexdigest()[:10]
            _pp.setdefault(hoy, []); (_hp in _pp[hoy]) or _pp[hoy].append(_hp)
            for _d in [d for d in _pp if d < (ahora - datetime.timedelta(days=30)).strftime("%Y-%m-%d")]: _pp.pop(_d)
            for f in cuales:
                try:
                    post(f"{IG}/messages", recipient=json.dumps({"id": pid}),
                         message=json.dumps({"attachment": {"type": "video" if f.endswith(".mp4") else "image", "payload": {"url": f if f.startswith("http") else BASE_FOTOS + f}}}))
                    log.setdefault("fotos", {}); log["fotos"][hoy] = log["fotos"].get(hoy, 0) + 1
                except urllib.error.HTTPError as e:
                    print("error foto:", e.code); log["ultimo_error"] = f"foto {e.code}"; break
        except urllib.error.HTTPError as e:
            try: det = json.loads(e.read().decode()).get("error", {}); det = f"{det.get('code')}/{det.get('error_subcode')} {det.get('message','')[:110]}"
            except Exception: det = ""
            errores += 1; print("error instagram:", e.code, det); log["ultimo_error"] = f"instagram {e.code} {det}"[:220]
            log["ultimo"].pop(clave, None)   # que lo reintente en la próxima vuelta
            if "(#4)" in str(det) or e.code == 429:
                log["pausa_ig_hasta"] = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=20)).strftime("%Y-%m-%dT%H:%M:%S")
                break   # límite de pedidos de Instagram: no cuenta como intento, se reintenta en la próxima vuelta
            log.setdefault("reintentos", {}); log["reintentos"][clave] = log["reintentos"].get(clave, 0) + 1
            if log["reintentos"][clave] >= 4: log["ultimo"][clave] = h   # después de 4 intentos lo deja
        if usados + enviados >= TOPE_DIA: break
    # Comentarios en publicaciones de las últimas 48 h: respuesta corta y con onda al toque (ayuda a viralizar).
    _ct = log.get("comentarios_ts", "2000-01-01T00:00:00")
    _ahu = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    _cmt_ok = (datetime.datetime.strptime(_ahu, "%Y-%m-%dT%H:%M:%S") - datetime.datetime.strptime(_ct, "%Y-%m-%dT%H:%M:%S")).total_seconds() >= 300
    if _cmt_ok: log["comentarios_ts"] = _ahu   # comentarios cada 5 min: cada consulta cuenta para el límite de Instagram
    try:
        if not _cmt_ok: raise StopIteration
        cr = log.setdefault("comentarios_resp", {}); hechos_c = 0; vistos_c = 0
        for md in get(f"{IG}/media", fields="id,timestamp,caption", limit=4).get("data", []):
            if (ahora - fecha(md["timestamp"])).total_seconds() > 48 * 3600: continue
            for cm in get(f"{md['id']}/comments", fields="id,text,username,timestamp,replies{username}", limit=50).get("data", []):
                if hechos_c >= 8: break
                if cm.get("username") == YO or cm["id"] in cr: continue
                if any(r.get("username") == YO for r in (cm.get("replies") or {}).get("data", [])): cr[cm["id"]] = hoy; continue
                if (ahora - fecha(cm["timestamp"])).total_seconds() < 60: continue
                txt_c = (cm.get("text") or "").strip()
                if re.fullmatch(r"(?:@[\w.]+[\s,]*)+[^\w]*", txt_c):   # solo etiquetas (sorteo): respuesta fija, sin gastar IA
                    cr[cm["id"]] = hoy; vistos_c += 1
                    post(f"{cm['id']}/replies", message=random.choice(ETIQUETAS_RESP)); hechos_c += 1; salto("comentario")
                    continue
                sistema = sistema or instrucciones()
                nota = (COMENTARIO + "\nPUBLICACIÓN: " + (md.get("caption") or "")[:300])
                resp = claude(sistema, [{"de": "cliente", "texto": cm.get("text") or "", "hora": ""}], "comentario", nota)
                cr[cm["id"]] = hoy; vistos_c += 1
                if resp and not resp.strip().upper().startswith("NADA"):
                    if re.search(r"\$|\d\s*mil\b|\d{2,3}\.\d{3}|\bk\b|\d+\s*lucas", resp, re.I):   # nunca precios en público
                        resp = random.choice(["Te escribimos por privado con precios y fechas libres 👀 fijate en tus mensajes 📩", "Ya te llega por privado toda la info 😉", "Te mandamos al privado las fechas y promos de esta semana 🔥"])
                    post(f"{cm['id']}/replies", message=resp.strip()[:300]); hechos_c += 1; salto("comentario")
                    if re.search(r"privad|mensaje|\bmd\b|📩", resp, re.I):
                        # Le prometimos el privado: se lo mandamos de verdad (respuesta privada al comentario, Instagram deja una por comentario)
                        try:
                            dm = claude(sistema, [{"de": "sistema", "texto": "Esta persona comentó en una publicación nuestra y le dijimos en público que le escribíamos por privado. Este es el PRIMER mensaje privado: saludá, respondé lo que preguntó con precio y fechas libres si corresponde, corto, y terminá con una pregunta.", "hora": ""},
                                              {"de": "cliente", "texto": f"(comentario en la publicación \"{(md.get('caption') or '')[:120]}\"): {txt_c}", "hora": ""}], "comentario_dm")
                            dm = limpiar(dm)
                            if dm and not dm.upper().startswith("NADA"):
                                post(f"{IG}/messages", recipient=json.dumps({"comment_id": cm["id"]}), message=json.dumps({"text": dm[:950]}))
                                log.setdefault("privados_comentarios", {}); log["privados_comentarios"][hoy] = log["privados_comentarios"].get(hoy, 0) + 1
                        except Exception as e2:
                            log["ultimo_error"] = f"privado comentario {type(e2).__name__}"
        corte_c = (ahora - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
        log["comentarios_resp"] = {k: v for k, v in cr.items() if v >= corte_c}
        if vistos_c: json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)   # guardar siempre: si no, re-analiza los mismos comentarios cada minuto
    except StopIteration:
        pass
    except Exception as e:
        print("error comentarios:", type(e).__name__)
    d = log["dias"].setdefault(hoy, {"enviados": 0, "nada": 0, "errores": 0})
    d["enviados"] += enviados; d["nada"] += nadas; d["errores"] += errores
    if enviados or nadas or errores:
        log["actualizado"] = ahora.strftime("%Y-%m-%d %H:%M")
        json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
    guardar_tibios()
    corte_r = (ahora - datetime.timedelta(days=10)).strftime("%Y-%m-%d")
    log["recordados"] = {k: v for k, v in log.get("recordados", {}).items() if v >= corte_r}
    if USO["llamadas"]:
        c = log.setdefault("costo", {}).setdefault(hoy, {"in": 0, "out": 0, "llamadas": 0})
        for k2 in ("in", "out", "cache_w", "cache_r", "llamadas"): c[k2] = c.get(k2, 0) + USO[k2]
        c["usd"] = round(c["in"] / 1e6 * PRECIO_IN + c["out"] / 1e6 * PRECIO_OUT
                         + c.get("cache_w", 0) / 1e6 * PRECIO_CW + c.get("cache_r", 0) / 1e6 * PRECIO_CR, 4)
        pt = c.setdefault("por_tipo", {})
        for tp, v in USO_TIPO.items():
            x = pt.setdefault(tp, {"llamadas": 0, "usd": 0.0}); x["llamadas"] += v["llamadas"]; x["usd"] = round(x["usd"] + v["usd"], 4)
        mes = hoy[:7]
        log["costo_mes"] = {mes: round(sum(v.get("usd", 0) for k2, v in log["costo"].items() if k2.startswith(mes)), 3)}
    log["motivos"] = motivos; log["revisado"] = ahora.strftime("%Y-%m-%d %H:%M")
    json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
    print(f"enviados {enviados} nada {nadas} errores {errores}", motivos)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        tb = traceback.extract_tb(e.__traceback__)[-1]
        try:
            lg = leer("rapido.log.json", {}); lg["crash"] = f"{ahora.strftime('%d/%m %H:%M')} {type(e).__name__} línea {tb.lineno}: {tb.line}"[:300]
            json.dump(lg, open(LOG, "w"), ensure_ascii=False, indent=1)
        except Exception: pass
        raise
