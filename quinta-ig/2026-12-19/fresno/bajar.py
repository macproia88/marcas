"""Baja las últimas fotos públicas de @quintalosfresno (Business Discovery) para una historia de recomendación que pidió Juan."""
import os, json, urllib.request, urllib.parse
A = os.path.dirname(os.path.abspath(__file__)); T = os.environ["IG_TOKEN"].strip().strip('"'); IG = os.environ["IG_ID"]
campos = "username,name,biography,followers_count,media.limit(25){media_type,media_url,permalink,children{media_type,media_url}}"
q = urllib.parse.urlencode({"fields": f"business_discovery.username(quintalosfresno){{{campos}}}", "access_token": T})
try:
    b = json.load(urllib.request.urlopen(f"https://graph.facebook.com/v23.0/{IG}?{q}", timeout=30))["business_discovery"]
except urllib.error.HTTPError as e:
    json.dump({"error": e.read().decode()[:400]}, open(f"{A}/info.json", "w")); raise SystemExit
urls = []
for m in (b.get("media") or {}).get("data", []):
    if m.get("media_type") == "IMAGE": urls.append(m["media_url"])
    elif m.get("media_type") == "CAROUSEL_ALBUM":
        urls += [c["media_url"] for c in (m.get("children") or {}).get("data", []) if c.get("media_type") == "IMAGE"]
for i, u in enumerate(urls[:16]):
    urllib.request.urlretrieve(u, f"{A}/f{i:02d}.jpg")
json.dump({"nombre": b.get("name"), "bio": b.get("biography"), "seguidores": b.get("followers_count"), "fotos": len(urls[:16])}, open(f"{A}/info.json", "w"), ensure_ascii=False)
