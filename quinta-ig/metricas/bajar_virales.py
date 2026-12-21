"""Baja las fotos de las publicaciones con más vistas (para analizarlas). Temporal."""
import json, os, urllib.request
A = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(A, "virales"); os.makedirs(D, exist_ok=True)
d = json.load(open(os.path.join(A, "todas.json")))
d.sort(key=lambda m: -((m.get("metricas") or {}).get("views") or 0))
for i, m in enumerate(d[:10]):
    urls = m.get("hijos") or [m.get("media_url") or m.get("thumbnail_url")]
    for j, u in enumerate(urls[:6]):
        if not u: continue
        try: urllib.request.urlretrieve(u, os.path.join(D, f"{i:02d}_{j}.{'mp4' if '.mp4' in u else 'jpg'}"))
        except Exception as e: print(i, j, e)
