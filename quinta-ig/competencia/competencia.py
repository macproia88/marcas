"""Cuentas de la competencia (Business Discovery): seguidores, publicaciones y todas sus publicaciones con fecha e interacciones.
Uso (GitHub Actions): IG_TOKEN=... python3 competencia.py -> datos.json con historial."""
import os, json, datetime, urllib.request, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__))
IG = "17841454960836233"
CUENTAS = [u.strip() for u in open(os.path.join(AQUI, "cuentas.txt")) if u.strip()]
T = os.environ["IG_TOKEN"].strip().strip('"')
hoy = (datetime.datetime.utcnow() - datetime.timedelta(hours=3)).strftime("%Y-%m-%d %H:%M")
f = os.path.join(AQUI, "datos.json")
d = json.load(open(f)) if os.path.exists(f) else {"historial": {}}
res = {}
for u in CUENTAS:
    pubs, after = [], None
    try:
        for _ in range(12):
            med = "media.limit(50)" + (f".after({after})" if after else "")
            campos = f"username,name,biography,website,followers_count,follows_count,media_count,{med}{{timestamp,like_count,comments_count,media_type,media_product_type,caption,permalink}}"
            q = urllib.parse.urlencode({"fields": f"business_discovery.username({u}){{{campos}}}", "access_token": T})
            b = json.load(urllib.request.urlopen(f"https://graph.facebook.com/v23.0/{IG}?{q}", timeout=40))["business_discovery"]
            m = b.get("media") or {}
            pubs += [{**x, "caption": (x.get("caption") or "")[:300]} for x in m.get("data", [])]
            after = (m.get("paging") or {}).get("cursors", {}).get("after")
            if not (m.get("paging") or {}).get("next") or not after: break
        res[u] = {k: b.get(k) for k in ("name", "biography", "website", "followers_count", "follows_count", "media_count")}
        res[u]["publicaciones"] = pubs
    except urllib.error.HTTPError as e:
        res[u] = {"error": json.loads(e.read().decode() or "{}").get("error", {}).get("message", str(e))[:200], "publicaciones": pubs}
    except Exception as e:
        res[u] = {"error": str(e)[:200], "publicaciones": pubs}
d["actualizado"] = hoy; d["cuentas"] = res
d.setdefault("historial", {})[hoy] = {u: v.get("followers_count") for u, v in res.items() if v.get("followers_count")}
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
print({u: (v.get("followers_count"), len(v["publicaciones"]), v.get("error")) for u, v in res.items()})
