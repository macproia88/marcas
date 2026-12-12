"""Une reservas nuevas (cifradas con el código de Juan) a reservas.enc.json (clave PRECIOS_KEY)
y deja siempre una copia completa cifrada con el código (reservas.codigo.enc.json),
para poder abrirla sin la clave de precios. Si falta algún secreto, no hace nada."""
import json, os, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
AQUI = os.path.dirname(os.path.abspath(__file__))
K = os.environ.get("PRECIOS_KEY", "").strip(); C = os.environ.get("RESERVAS_CODIGO", "").strip()
if not (K and C): raise SystemExit(0)
k = base64.b64decode(K)
def de_clave(p):
    e = json.load(open(p)); return json.loads(AESGCM(k).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))
def a_clave(p, d):
    iv = os.urandom(12); json.dump({"iv": base64.b64encode(iv).decode(), "data": base64.b64encode(AESGCM(k).encrypt(iv, json.dumps(d, ensure_ascii=False).encode(), None)).decode()}, open(p, "w"))
def kc(salt, it): return PBKDF2HMAC(hashes.SHA256(), 32, salt, it).derive(C.encode())
def de_codigo(p):
    e = json.load(open(p)); return json.loads(AESGCM(kc(base64.b64decode(e["salt"]), e["iter"])).decrypt(base64.b64decode(e["iv"]), base64.b64decode(e["data"]), None))
def a_codigo(p, d):
    salt = os.urandom(16); iv = os.urandom(12)
    json.dump({"salt": base64.b64encode(salt).decode(), "iv": base64.b64encode(iv).decode(), "iter": 200000,
               "data": base64.b64encode(AESGCM(kc(salt, 200000)).encrypt(iv, json.dumps(d, ensure_ascii=False).encode(), None)).decode()}, open(p, "w"))
P = os.path.join(AQUI, "reservas.enc.json"); N = os.path.join(AQUI, "reservas.nuevas.enc.json"); COP = os.path.join(AQUI, "reservas.codigo.enc.json")
R = de_clave(P); cambio = False
if os.path.exists(N):
    for r in de_codigo(N):
        R = [x for x in R if not (x.get("cliente") == r.get("cliente") and x.get("fecha") == r.get("fecha") and x.get("quinta") == r.get("quinta"))] + [r]
    a_clave(P, R); os.remove(N); cambio = True
huella = hashlib.sha256(json.dumps(R, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
hp = os.path.join(AQUI, "reservas.codigo.huella")
if cambio or not os.path.exists(COP) or (open(hp).read().strip() if os.path.exists(hp) else "") != huella:
    a_codigo(COP, R); open(hp, "w").write(huella)
