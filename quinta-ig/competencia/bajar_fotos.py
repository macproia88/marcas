"""Temporal: baja las fotos públicas de una cuenta (Business Discovery) para armar una propuesta. Se borra después."""
import os, json, urllib.request, urllib.parse
AQUI=os.path.dirname(os.path.abspath(__file__)); IG="17841454960836233"; T=os.environ["IG_TOKEN"].strip().strip('"')
u=open(os.path.join(AQUI,"bajar.txt")).read().strip()
q=urllib.parse.urlencode({"fields":f"business_discovery.username({u}){{media.limit(25){{media_type,media_url,thumbnail_url,children{{media_type,media_url}}}}}}","access_token":T})
d=json.load(urllib.request.urlopen(f"https://graph.facebook.com/v23.0/{IG}?{q}",timeout=40))["business_discovery"]["media"]["data"]
urls=[]
for m in d:
    for c in (m.get("children") or {}).get("data",[]) or [m]:
        if c.get("media_type")=="IMAGE" and c.get("media_url"): urls.append(c["media_url"])
        elif c.get("media_type")=="VIDEO" and c.get("media_url"): urls.append(c["media_url"])
os.makedirs(os.path.join(AQUI,"tmp"),exist_ok=True); n=0
for i,x in enumerate(urls[:30]):
    ext=".mp4" if ".mp4" in x.split("?")[0] else ".jpg"
    try:
        open(os.path.join(AQUI,"tmp",f"{i:02d}{ext}"),"wb").write(urllib.request.urlopen(x,timeout=60).read()); n+=1
    except Exception as e: print("err",i,e)
print("bajadas",n)
