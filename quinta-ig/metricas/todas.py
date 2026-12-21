"""Baja TODAS las publicaciones de la cuenta con sus números (para analizar qué se viralizó). Solo lectura."""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metricas as M
out, r = [], M.get(f"{M.IG}/media", fields="id,caption,media_type,media_product_type,timestamp,permalink,thumbnail_url,media_url,like_count,comments_count", limit=100)
while True:
    for m in r.get("data", []):
        m["metricas"] = M.insights_media(m["id"], m.get("media_type"), m.get("media_product_type"))
        m["caption"] = (m.get("caption") or "")[:600]
        if m.get("media_type") == "CAROUSEL_ALBUM":
            try: m["hijos"] = [c.get("media_url") for c in M.get(f"{m['id']}/children", fields="media_url,media_type").get("data", [])]
            except Exception: pass
        out.append(m)
    nxt = (r.get("paging") or {}).get("next")
    if not nxt: break
    r = json.load(urllib.request.urlopen(nxt, timeout=30))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "todas.json"), "w"), ensure_ascii=False, indent=1)
print("publicaciones", len(out))
