"""Página para la reunión: cómo estaba la cuenta, cómo está hoy y qué se va a publicar.
Lee metricas/datos.json y cola.json. Escribe propuesta/index.html (misma URL de siempre)."""
import json, os, sys, datetime, html
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(B))
sys.path.insert(0, os.path.join(RAIZ, "tablero-auto"))
import nav as NAV

AR = datetime.timezone(datetime.timedelta(hours=-3))
d = json.load(open(os.path.join(B, "metricas", "datos.json")))
cola = json.load(open(os.path.join(B, "cola.json")))
dias, seg = d["dias"], d["seguidores_hist"]
ARRANQUE = "2026-12-11"


def rango(a, b): return [k for k in sorted(dias) if a <= k <= b]


antes = rango("2026-12-01", "2026-12-10"); hoy_d = datetime.datetime.now(AR).strftime("%Y-%m-%d")
desp = [k for k in rango(ARRANQUE, hoy_d) if k < hoy_d] or rango(ARRANQUE, hoy_d)
prom = lambda ks, m: round(sum(dias[k].get(m, 0) or 0 for k in ks) / max(1, len(ks)))
tot = lambda ks, m: sum(dias[k].get(m, 0) or 0 for k in ks)
s_ult = seg[max(seg)]; s_arr = seg.get("2026-12-10"); s_ant0 = seg.get("2026-11-30")
dias_desp = (datetime.date.fromisoformat(max(seg)) - datetime.date(2026, 12, 10)).days
pubs = sorted([p for p in d["publicaciones"] if p["timestamp"][:10] >= ARRANQUE], key=lambda p: p["timestamp"])
hist = sorted([h for h in d["historias"] if h["timestamp"][:10] >= ARRANQUE], key=lambda h: h["timestamp"])
ultima_antes = max(p["timestamp"][:10] for p in d["publicaciones"] if p["timestamp"][:10] < ARRANQUE)
sin_pub = (datetime.date(2026, 12, 11) - datetime.date.fromisoformat(ultima_antes)).days
f = lambda n: f"{n:,}".replace(",", ".")
veces = round(prom(desp, "reach") / max(1, prom(antes, "reach")))

def hora_ar(ts): return datetime.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).astimezone(AR)
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

salio = ""
for p in pubs:
    m = p["metricas"]; t = hora_ar(p["timestamp"]); cap = html.escape(p["caption"].split("\n")[0][:70])
    salio += f"<tr><td>{DIAS[t.weekday()]} {t:%d/%m %H:%M}</td><td>Reel</td><td>{cap}</td><td>{f(m.get('views',0))}</td><td>{f(m.get('reach',0))}</td><td>{m.get('total_interactions',0)}</td><td>{m.get('shares',0)}</td></tr>"
for h in hist:
    m = h["metricas"]; t = hora_ar(h["timestamp"])
    salio += f"<tr><td>{DIAS[t.weekday()]} {t:%d/%m %H:%M}</td><td>Historia</td><td>{'Imagen' if h['media_type']=='IMAGE' else 'Video'}</td><td>{f(m.get('views',0))}</td><td>{f(m.get('reach',0))}</td><td>—</td><td>{m.get('shares',0)}</td></tr>"

ahora = datetime.datetime.now(AR)
viene = ""
hechos = json.load(open(os.path.join(B, "cola.hechos.json"))) if os.path.exists(os.path.join(B, "cola.hechos.json")) else {}
for x in sorted([x for x in cola if x["estado"] == "pendiente" and x["id"] not in hechos and x["fecha"] >= ahora.strftime("%Y-%m-%d %H:%M")], key=lambda x: x["fecha"]):
    t = datetime.datetime.strptime(x["fecha"], "%Y-%m-%d %H:%M")
    rel = os.path.relpath(os.path.join(RAIZ, x["media"][0]), os.path.join(B, "propuesta"))
    es_img = rel.endswith(".jpg")
    port = rel.replace(".mp4", "-portada.jpg")
    media = f'<img src="{rel}">' if es_img else f'<video src="{rel}" poster="{port}" controls playsinline preload="none"></video>'
    viene += f"""<div class="dia"><div class="dia-top"><h3>{DIAS[t.weekday()]} {t:%d/%m}</h3><span class="tag">{'Historia' if x['tipo']=='STORY' else 'Reel'} · {t:%H:%M} hs</span><span class="ok">Aprobado ✓</span></div>
<div class="piezas">{media}<div class="texto">{html.escape(x['texto']) or '<i>Historia sin texto</i>'}</div></div></div>\n"""

links = ["<b>Instagram La Presumida</b>"] + [f'<a href="{h if h.startswith("http") else NAV.BASE + h}">{n}</a>' for h, n in NAV.PAGINAS]
pag = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>La Presumida · Instagram: antes, hoy y lo que viene</title>
<style>
:root{{--mo:#E2A72E;--cr:#FBF4E6;--te:#B5532F;--tx:#3a2a1f}}
body{{margin:0;background:var(--cr);color:var(--tx);font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}}
header{{background:var(--te);color:#fff;padding:22px 18px}} header h1{{margin:0;font-size:24px}} header p{{margin:6px 0 0;opacity:.9;font-size:14px}}
main{{max-width:980px;margin:0 auto;padding:16px}} h2{{color:var(--te);margin:26px 0 10px}}
.vs{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .col{{background:#fff;border-radius:14px;padding:16px;border-top:6px solid #bbb}} .col.hoy{{border-top-color:var(--mo)}}
.col h3{{margin:0 0 10px}} .kpi{{display:flex;justify-content:space-between;border-bottom:1px solid #eee;padding:7px 0;font-size:15px}} .kpi b{{font-size:18px}}
.historia{{background:#fff;border-left:6px solid var(--mo);border-radius:10px;padding:14px 16px;line-height:1.5}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;font-size:14px}} th,td{{padding:8px;border-bottom:1px solid #eee;text-align:left}} th{{background:var(--mo);color:#fff}}
.dia{{background:#fff;border-radius:14px;padding:12px;margin:10px 0}} .dia-top{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}} .dia-top h3{{margin:0}}
.tag{{background:var(--mo);color:#fff;border-radius:20px;padding:3px 10px;font-size:13px}} .ok{{color:#2e7d32;font-weight:600;font-size:13px}}
.piezas{{display:flex;gap:14px;margin-top:10px;flex-wrap:wrap}} video,.piezas img{{width:220px;border-radius:12px;background:#000}} .texto{{white-space:pre-wrap;font-size:14px;flex:1;min-width:220px}}
footer{{background:#2b2b2b;color:#ddd;padding:14px;font-size:13px;margin-top:30px}} footer a{{color:#fff;margin-right:14px}}
@media(max-width:640px){{.vs{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Instagram La Presumida · antes, hoy y lo que viene</h1><p>Última actualización: {ahora:%d/%m/%Y %H:%M} hs · datos de Instagram al {d['actualizado']}</p></header>
<main>
<h2>Cómo estaba y cómo está hoy</h2>
<div class="vs">
<div class="col"><h3>Antes (1 al 10 de diciembre)</h3>
<div class="kpi"><span>Días sin publicar</span><b>{sin_pub}</b></div>
<div class="kpi"><span>Personas alcanzadas por día</span><b>{prom(antes,'reach')}</b></div>
<div class="kpi"><span>Interacciones en 10 días</span><b>{tot(antes,'total_interactions')}</b></div>
<div class="kpi"><span>Seguidores (30/11 → 10/12)</span><b>{f(s_ant0)} → {f(s_arr)} (+{s_arr-s_ant0})</b></div></div>
<div class="col hoy"><h3>Desde que publicamos (11/12 en adelante)</h3>
<div class="kpi"><span>Publicaciones</span><b>{len(pubs)} reels + {len(hist)} historias</b></div>
<div class="kpi"><span>Personas alcanzadas por día</span><b>{prom(desp,'reach')}</b></div>
<div class="kpi"><span>Interacciones en {len(desp)} días</span><b>{tot(desp,'total_interactions')}</b></div>
<div class="kpi"><span>Seguidores (10/12 → hoy)</span><b>{f(s_arr)} → {f(s_ult)} (+{s_ult-s_arr})</b></div></div>
</div>
<h2>La historia en pocas palabras</h2>
<div class="historia">La cuenta llevaba <b>{sin_pub} días sin publicar</b>: llegaba a unas <b>{prom(antes,'reach')} personas por día</b>, nadie interactuaba y los seguidores no crecían.
Desde el 11/12 publicamos seguido y el alcance pasó a <b>{prom(desp,'reach')} personas por día (unas {veces} veces más)</b>, con <b>{tot(desp,'total_interactions')} interacciones</b> y <b>+{s_ult-s_arr} seguidores en {dias_desp} días</b>.
El video del Club fue el mejor: lo compartieron 58 personas. La gente que nos ve es de nuestra zona: Beccar, Olivos, San Isidro, Florida.</div>
<h2>Lo que ya salió</h2>
<table><tr><th>Cuándo</th><th>Tipo</th><th>Qué</th><th>Vistas</th><th>Alcance</th><th>Interacciones</th><th>Compartidos</th></tr>{salio}</table>
<h2>Publicidad: a quién le llega</h2>
<p>Público guardado en Instagram para los anuncios: <b>"Vecinos La Presumida"</b>. 8 km alrededor de Av. Maipú 3500 (en el medio de Florida y Beccar), 25 a 65 años, intereses de pasta y cocina. Entre 644.000 y 758.000 personas.</p>
<img src="../img/publico-instagram.png" alt="Zona del público de publicidad" style="width:100%;max-width:640px;border-radius:12px;display:block">
<h2>Lo que se va a publicar</h2>
{viene or '<p>No hay publicaciones programadas.</p>'}
</main>
<footer>{' · '.join(links)}</footer></body></html>"""
open(os.path.join(B, "propuesta", "index.html"), "w").write(pag)
print("ok", prom(antes, 'reach'), prom(desp, 'reach'), veces, s_ult - s_arr, sin_pub)
