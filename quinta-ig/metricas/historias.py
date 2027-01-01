"""Insights de las historias activas de la quinta (vencen a las 24 h) + algunos posts puntuales. Guarda historias.json."""
import os, json, datetime, urllib.request, urllib.parse, urllib.error
IG="17841454960836233"; API="https://graph.facebook.com/v23.0"; T=os.environ["IG_TOKEN"].strip().strip('"')
def get(path, **p):
    p["access_token"]=T; return json.load(urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=30))
def ins(mid, mets):
    out={}
    for m in mets:
        try:
            r=get(f"{mid}/insights", metric=m)
            for d in r.get("data",[]): out[d["name"]]=d.get("values",[{}])[0].get("value", d.get("total_value",{}).get("value"))
        except urllib.error.HTTPError as e: out[m]="err"
    return out
H=["reach","views","replies","shares","profile_visits","follows","navigation","total_interactions"]
res={"hora":(datetime.datetime.utcnow()-datetime.timedelta(hours=3)).strftime("%Y-%m-%d %H:%M"),"historias":[],"posts":[]}
for s in get(f"{IG}/stories", fields="id,timestamp,media_type", limit=50).get("data",[]):
    res["historias"].append({"id":s["id"],"hora":s["timestamp"],**ins(s["id"],H)})
for mid in [x for x in os.environ.get("POSTS","").split(",") if x]:
    res["posts"].append({"id":mid,**ins(mid,["reach","views","shares","saved","total_interactions","profile_visits","follows"])})
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"historias.json"),"w"),ensure_ascii=False,indent=1)
print(len(res["historias"]),"historias")
