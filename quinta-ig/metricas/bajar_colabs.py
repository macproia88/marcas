"""Baja todos los reels/posteos donde @quintaelflorido es colaborador o está etiquetado.
Uso (en Actions, secret IG_TOKEN): python3 bajar_colabs.py carpeta_destino"""
import json, os, sys, urllib.request
import metricas as m
destino = sys.argv[1]; os.makedirs(destino, exist_ok=True)
CAMPOS = {"tags": "id,permalink,media_type,media_url,timestamp,caption,username,children{media_type,media_url}",
          "media": "id,shortcode,permalink,media_type,media_url,timestamp,caption,username,children{media_type,media_url}"}

def recorrer(ruta, campos, maxpag=40):
    url, pag = ruta, 0
    while url and pag < maxpag:
        try:
            r = m.get(url, fields=campos, limit=50) if pag == 0 else json.loads(urllib.request.urlopen(url, timeout=60).read())
        except Exception as e:
            print("  error en", ruta, str(e)[:150]); return
        for it in r.get("data", []):
            yield it
        url = (r.get("paging") or {}).get("next"); pag += 1

vistos, indice = set(), []
fuentes = [("tags", f"{m.IG}/tags"), ("media", f"{m.IG}/media")]
for tipo, ruta in fuentes:
    for it in recorrer(ruta, CAMPOS[tipo]):
        due = (it.get("username") or "").lower()
        if tipo == "media":
            print("LISTA", (it.get("timestamp") or "")[:10], due, it.get("media_type"), it.get("permalink"), (it.get("caption") or "")[:70].replace("\n", " "))
            pedir = [x for x in os.environ.get("CODIGOS", "").split() if x]
            if not ((pedir and (it.get("shortcode") in pedir)) or (not pedir and due not in ("", "quintaelflorido"))):
                continue
        if it["id"] in vistos:
            continue
        vistos.add(it["id"])
        base = f"{(it.get('timestamp') or '')[:10]}_{due or 'x'}_{it.get('shortcode') or (it.get('permalink') or '').rstrip('/').split('/')[-1] or it['id']}"
        archivos = [it] + [c for c in (it.get("children") or {}).get("data", [])]
        bajados = []
        for i, a in enumerate(archivos):
            u = a.get("media_url")
            if not u: continue
            ext = "mp4" if a.get("media_type") == "VIDEO" else "jpg"
            nom = f"{base}{'' if i == 0 else '_' + str(i)}.{ext}"
            try:
                urllib.request.urlretrieve(u, os.path.join(destino, nom)); bajados.append(nom)
            except Exception as e:
                print("  no se pudo bajar", nom, str(e)[:100])
        indice.append({"fuente": tipo, "de": due, "fecha": it.get("timestamp"), "tipo": it.get("media_type"),
                       "link": it.get("permalink"), "texto": (it.get("caption") or "")[:300], "archivos": bajados})
        print(tipo, due, it.get("timestamp", "")[:10], it.get("media_type"), len(bajados), "archivos")
indice.sort(key=lambda x: x["fecha"] or "")
json.dump(indice, open(os.path.join(destino, "indice.json"), "w"), ensure_ascii=False, indent=1)
print("TOTAL", len(indice))
