"""Solo lectura: busca charlas de los últimos 4 días donde el cliente preguntó por el 24/25 de diciembre (Nochebuena/Navidad).
No manda nada. Deja la lista cifrada con una clave temporal (el repo es público)."""
import json, re, os, base64, urllib.request
import rapido as r
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
PAT = re.compile(r"\b24\b|\b25\b|24\s*/\s*12|25\s*/\s*12|noche\s*buena|nochebuena|navidad|24\s*y\s*25|24\s*al\s*25", re.I)
convs, pag = [], r.get(f"{r.IG}/conversations", platform="instagram", limit=100,
                        fields="id,updated_time,participants,messages.limit(20){id,from,message,created_time}")
while True:
    for c in pag.get("data", []):
        if (r.ahora - r.fecha(c["updated_time"])).total_seconds() > 5 * 86400: pag = {}; break
        convs.append(c)
    nxt = (pag.get("paging") or {}).get("next") if pag else None
    if not nxt: break
    pag = json.load(urllib.request.urlopen(nxt, timeout=30))
out = []
for c in convs:
    msgs = (c.get("messages") or {}).get("data", [])
    cli = [m for m in msgs if (m.get("from") or {}).get("username") != r.YO]
    if not cli: continue
    rec = [m for m in cli if (r.ahora - r.fecha(m["created_time"])).total_seconds() <= 4 * 86400]
    if not any(PAT.search(m.get("message") or "") for m in rec): continue
    if any(t in (m.get("message") or "") for m in msgs for t in r.NO_CLIENTE): continue
    u = next((p.get("username") for p in (c.get("participants") or {}).get("data", []) if p.get("username") != r.YO), "?")
    ult = cli[0]; edad = (r.ahora - r.fecha(ult["created_time"])).total_seconds() / 3600
    out.append({"usuario": u, "pid": next((p.get("id") for p in (c.get("participants") or {}).get("data", []) if p.get("username") != r.YO), None),
                "horas_desde_ultimo": round(edad, 1),
                "charla": [("NOS: " if (m.get("from") or {}).get("username") == r.YO else "CLI: ") + (m.get("message") or "[adj]") + " (" + r.fecha(m["created_time"]).strftime("%d/%m %H:%M") + ")" for m in reversed(msgs[:10])]})
pub = serialization.load_pem_public_key(open("clave-temporal.pub.pem", "rb").read())
k = AESGCM.generate_key(256); iv = os.urandom(12)
json.dump({"k": base64.b64encode(pub.encrypt(k, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))).decode(),
           "iv": base64.b64encode(iv).decode(), "data": base64.b64encode(AESGCM(k).encrypt(iv, json.dumps(out, ensure_ascii=False).encode(), None)).decode()},
          open("busqueda-24-25.enc.json", "w"))
print("revisadas", len(convs), "encontradas", len(out))
