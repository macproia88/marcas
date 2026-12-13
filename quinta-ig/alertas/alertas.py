"""Corre todos los días (workflow alertas-quinta.yml):
1) Alerta de calor: si el pronóstico (Open-Meteo, General Rodríguez) marca 31° o más hoy o en los 3 días siguientes,
   arma una historia con las fechas libres y la pone en la cola. No repite en 2 días salvo que suba 2° o más.
2) Calendario de fechas libres: lunes y jueves (y días extra de empuje), dos historias: quinta de día y casa.
Todo sale de datos reales: pronóstico y calendario del robot. Sin precios ni WhatsApp."""
import json, os, sys, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piezas
ART = datetime.timezone(datetime.timedelta(hours=-3))
ahora = datetime.datetime.now(ART); hoy = ahora.date()
A = os.path.join(piezas.Q, "alertas"); EST = os.path.join(A, "estado.json"); COLA = os.path.join(piezas.Q, "publicador", "cola.json")
FOTO = os.path.join(piezas.Q, "fotos-limpias", "limpia-08.jpg"); FOTO_CASA = os.path.join(piezas.Q, "fotos-casa", "casa-pileta-sol.jpg")
UMBRAL = 31.0
EXTRA = {"2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20"}  # empuje aguinaldo
est = json.load(open(EST)) if os.path.exists(EST) else {}
cola = json.load(open(COLA)); ids = {x["id"] for x in cola}
rel = lambda p: os.path.relpath(p, piezas.RAIZ)
def encolar(i, media, hora):
    if i in ids: return
    f = max(ahora + datetime.timedelta(minutes=10), datetime.datetime.combine(hoy, datetime.time(*hora), ART))
    cola.append({"id": i, "tipo": "STORY", "media": [rel(media)], "texto": "", "fecha": f.strftime("%Y-%m-%d %H:%M"), "estado": "pendiente"})
    ids.add(i); print("encolada", i, f)

# 1) calor
try:
    url = "https://api.open-meteo.com/v1/forecast?latitude=-34.61&longitude=-58.95&daily=temperature_2m_max&timezone=America%2FArgentina%2FBuenos_Aires&forecast_days=4"
    dd = json.loads(urllib.request.urlopen(url, timeout=30).read())["daily"]
    pron = list(zip(dd["time"], dd["temperature_2m_max"])); print("pronóstico", pron)
    calientes = [(datetime.date.fromisoformat(t), v) for t, v in pron if v is not None and v >= UMBRAL]
    if calientes:
        dia, temp = max(calientes, key=lambda x: x[1])
        ult = est.get("alerta"); repetir = True
        if ult:
            dias = (hoy - datetime.date.fromisoformat(ult["fecha"])).days
            repetir = dias >= 2 or temp >= ult["temp"] + 2
        if repetir:
            img = piezas.alerta(temp, dia, FOTO, os.path.join(A, "historias", f"calor-{hoy}.jpg"), hoy)
            encolar(f"h-calor-{hoy}", img, (9, 30)); est["alerta"] = {"fecha": hoy.isoformat(), "temp": temp, "dia": dia.isoformat()}
        else: print("ya se avisó hace poco")
    else: print("sin calor fuerte")
except Exception as e:
    print("clima no disponible:", e)

# 2) calendario
if hoy.weekday() in (0, 3) or hoy.isoformat() in EXTRA or os.environ.get("FORZAR_CALENDARIO"):
    a = piezas.calendario("dia", "Quinta de día", FOTO, os.path.join(A, "historias", f"libres-dia-{hoy}.jpg"), hoy)
    b = piezas.calendario("casa", "Casa con pileta", FOTO_CASA, os.path.join(A, "historias", f"libres-casa-{hoy}.jpg"), hoy)
    encolar(f"h-libres-dia-{hoy}", a, (12, 0)); encolar(f"h-libres-casa-{hoy}", b, (12, 5))
    est["calendario"] = hoy.isoformat()

json.dump(cola, open(COLA, "w"), ensure_ascii=False, indent=1)
json.dump(est, open(EST, "w"), ensure_ascii=False, indent=1)
