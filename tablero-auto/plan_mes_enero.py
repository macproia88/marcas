"""Página para Juan: enero completo día a día, venta vs plan para empatar la inflación (+31,9% vs ene 2026).
Lee la venta sola de data/ventas_diarias.json. El plan está en data/plan_ene_mes.json.
Uso: python3 tablero-auto/plan_mes_enero.py
"""
import json, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
PLAN = json.loads((RAIZ / 'tablero-auto/data/plan_ene_mes.json').read_text(encoding='utf-8'))
import sys; sys.path.insert(0, str(RAIZ / 'tablero-auto'))
from plan_objetivo import planes
_PO = planes('plan_ene_mes.json')
for _L, _m in PLAN.items():
    _p = dict(_PO[_L])
    for _x in _m['dias']: _x[3] = _p[_x[0]]

H = r'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Enero: venta vs inflación</title>
<style>
:root{--rojo:#B5473A;--osc:#3B2E2A;--verde:#2F6B2F;--gris:#6b6b6b;--fondo:#FAF5EF}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#222;font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:0 10px 24px}
header{background:var(--rojo);color:#fff;padding:18px 16px 16px}
header h1{margin:0;font-size:22px} header p{margin:4px 0 0;font-size:14px;opacity:.95}
.selector{display:flex;gap:6px;margin-top:12px;flex-wrap:wrap}
.selector button{flex:1;min-width:70px;padding:10px 6px;font:600 14px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;border:2px solid var(--rojo);background:#fff;color:var(--rojo);border-radius:8px;cursor:pointer}
.selector button.on{background:var(--rojo);color:#fff}
.upd{font-size:12px;color:var(--gris);text-align:right;padding:6px 4px 0}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:10px}
.card{border:1px solid #e5ded6;border-radius:10px;padding:10px 12px;background:var(--fondo)}
.card span{display:block;font-size:12px;color:var(--gris)} .card b{font-size:19px;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;margin-top:12px;font-variant-numeric:tabular-nums}
th{background:var(--osc);color:#fff;font-size:12px;font-weight:600;padding:8px 5px;text-align:right}
th:first-child{text-align:left}
td{padding:8px 5px;border-bottom:1px solid #e5ded6;text-align:right;white-space:nowrap}
td:first-child{text-align:left;font-weight:600}
td.g{color:var(--gris);font-size:13px}
tr.fin td{background:var(--fondo)} tr.hoy td{background:#FFF6D6} tr.sep td{border-top:2px solid var(--osc)}
.meta{font-weight:700;color:var(--rojo)} .ok{color:var(--verde);font-weight:700} .no{color:var(--rojo);font-weight:700} .vacio{color:#bbb}
.acum{margin-top:16px;border:2px solid var(--osc);border-radius:10px;overflow:hidden}
.acum h2{margin:0;background:var(--osc);color:#fff;font-size:15px;padding:9px 12px}
.acum .fila{display:flex;justify-content:space-between;padding:9px 12px;border-bottom:1px solid #e5ded6}
.acum .fila:last-child{border-bottom:0} .acum .fila b{font-variant-numeric:tabular-nums}
.nota{font-size:12px;color:var(--gris);margin-top:12px;line-height:1.5}
@media (max-width:480px){td,th{padding-left:3px;padding-right:3px} td{font-size:13px} td.g{font-size:11px} th{font-size:11px}}
</style></head><body>
<header><h1 id="nom">Enero · Los 3 locales</h1><p>Venta día a día contra el plan para empatar la inflación (+31,9% vs enero 2026)</p></header>
<div class="wrap">
<div class="selector" id="sel"><button data-l="Total">Los 3</button><button data-l="Florida">Florida</button><button data-l="Beccar">Beccar</button><button data-l="Paz">Paz</button></div>
<div class="upd" id="upd">Cargando la venta…</div>
<div class="cards">
<div class="card"><span>Meta del mes</span><b id="c-meta">–</b></div>
<div class="card"><span>Vendido en el mes</span><b id="c-vend">–</b></div>
<div class="card"><span>Falta vender</span><b id="c-falta">–</b></div>
<div class="card"><span id="c-pdl">Por día que queda</span><b id="c-pd">–</b></div>
</div>
<table><thead><tr><th>Día</th><th>2026</th><th>Plan</th><th>Vendimos</th><th>Diferencia</th></tr></thead><tbody id="filas"></tbody></table>
<div class="acum"><h2 id="acum-tit">Acumulado</h2>
<div class="fila"><span>Había que vender</span><b id="a-plan">–</b></div>
<div class="fila"><span>Vendimos</span><b id="a-real">–</b></div>
<div class="fila"><span>Diferencia</span><b id="a-dif">–</b></div>
<div class="fila"><span>Crecimiento vs 2026 (días comparados)</span><b id="a-crec">–</b></div>
</div>
<p class="nota">En la tabla, M = millones. Meta del mes = enero 2026 × 1,319 (inflación), repartida día a día según lo que se vendió el día comparado de 2026.
De lunes a viernes se compara con la misma fecha de 2026 (29 contra 29); sábados contra sábados y domingos contra domingos. Los lunes 4, 11, 18 y 25 se comparan con el lunes de 2026 (esa fecha cayó domingo). El 1/1 está cerrado. Paz 4 y 5/1: Paz no abrió el lunes 5/1/2026, se usa el promedio de los otros lunes de enero.
Venta total del día (mostrador + apps), de los cierres de Maxi.
El día de hoy aparece en amarillo y no suma al acumulado hasta que cierra.</p>
</div>
<script>
const PL=__PLAN__;
const NOMS={Total:"Los 3 locales",Florida:"La Presumida Florida",Beccar:"La Presumida Beccar",Paz:"Pastas Paz"};
const COR=["Dom","Lun","Mar","Mié","Jue","Vie","Sáb"], DIAS=["domingo","lunes","martes","miércoles","jueves","viernes","sábado"];
const fmt=n=>"$"+Math.round(n).toLocaleString("es-AR"), mill=n=>"$"+(n/1e6).toLocaleString("es-AR",{minimumFractionDigits:1,maximumFractionDigits:1})+"M";
const dif=n=>(n>=0?"+":"−")+fmt(Math.abs(n));
const corto=n=>Math.abs(n)>=1e6?"$"+(n/1e6).toLocaleString("es-AR",{minimumFractionDigits:1,maximumFractionDigits:1})+"M":"$"+Math.round(n/1e3).toLocaleString("es-AR")+" mil";
const difc=n=>(n>=0?"+":"−")+corto(Math.abs(n));
const hoyAR=()=>new Intl.DateTimeFormat("en-CA",{timeZone:"America/Argentina/Buenos_Aires"}).format(new Date());
const horaAR=()=>+new Intl.DateTimeFormat("en-GB",{timeZone:"America/Argentina/Buenos_Aires",hour:"2-digit",hour12:false}).format(new Date());
const cerro=(f,hoy)=>f<hoy||(f===hoy&&horaAR()>=(new Date(f+"T12:00:00").getDay()===0?14:23));
let SEL=new URLSearchParams(location.search).get("local")||"Total"; if(!NOMS[SEL]) SEL="Total";
let DATOS=null;
function filas(L){ // [fecha, ref, v25, plan, real]
  const locs=L==="Total"?["Florida","Beccar","Paz"]:[L]; const m={};
  for(const l of locs) for(const [f,ref,v,p] of PL[l].dias){ if(!m[f]) m[f]={f,ref,v:0,p:0,r:null,n:0};
    m[f].v+=v; m[f].p+=p; const rr=DATOS&&DATOS.real[l][f]; if(rr!=null){m[f].r=(m[f].r||0)+rr; m[f].n++;} }
  for(const k in m) if(m[k].n<locs.length) m[k].r=(m[k].n?m[k].r:null), m[k].parcial=m[k].n>0&&m[k].n<locs.length;
  return {rows:Object.values(m).sort((a,b)=>a.f<b.f?-1:1), meta:locs.reduce((s,l)=>s+PL[l].meta,0)};
}
function pintar(){
  const {rows,meta}=filas(SEL), hoy=hoyAR(); let ap=0,ar=0,av=0,ult=null,vend=0,html="",quedan=0;
  for(const x of rows){
    const d=new Date(x.f+"T12:00:00"), rf=new Date(x.ref+"T12:00:00");
    const fc=cerro(x.f,hoy), cerrado=x.r!=null && fc && !x.parcial, esHoy=x.f===hoy&&!fc;
    if(x.r!=null) vend+=x.r; if(!cerrado) quedan++;
    let cls=(d.getDay()===0||d.getDay()===6)?"fin":""; if(esHoy) cls="hoy"; 
    let v='<span class="vacio">—</span>',df="";
    if(x.r!=null){ v=corto(x.r)+((esHoy||x.parcial)?'<br><span style="font-size:11px;color:#6b6b6b">'+(x.parcial?"falta un local":"en curso")+'</span>':"");
      if(cerrado){df=`<span class="${x.r>=x.p?"ok":"no"}">${difc(x.r-x.p)}</span>`; ap+=x.p; ar+=x.r; av+=x.v; ult=d;} }
    html+=`<tr class="${cls}"><td>${COR[d.getDay()]} ${String(d.getDate()).padStart(2,"0")}/01</td><td class="g">${corto(x.v)}<br>${COR[rf.getDay()]} ${String(rf.getDate()).padStart(2,"0")}/${String(rf.getMonth()+1).padStart(2,"0")}/26</td><td class="meta">${x.p?corto(x.p):"Cerrado"}</td><td>${v}</td><td>${df}</td></tr>`;
  }
  document.getElementById("filas").innerHTML=html;
  document.getElementById("nom").textContent="Enero · "+NOMS[SEL];
  document.getElementById("c-meta").textContent=mill(meta);
  document.getElementById("c-vend").textContent=mill(ar);
  const falta=Math.max(meta-ar,0); document.getElementById("c-falta").textContent=mill(falta);
  document.getElementById("c-pdl").textContent=`Por día que queda (${quedan} días)`;
  document.getElementById("c-pd").textContent=quedan?mill(falta/quedan):"–";
  if(ult){ document.getElementById("acum-tit").textContent=`Acumulado del 1/01 al ${DIAS[ult.getDay()]} ${String(ult.getDate()).padStart(2,"0")}/01`;
    document.getElementById("a-plan").textContent=fmt(ap); document.getElementById("a-real").textContent=fmt(ar);
    const e=document.getElementById("a-dif"); e.textContent=dif(ar-ap); e.className=ar>=ap?"ok":"no";
    const c=document.getElementById("a-crec"); const g=ar/av-1; c.textContent=(g>=0?"+":"")+(g*100).toFixed(1).replace(".",",")+"%"; c.className=g>=0.319?"ok":"no"; }
  for(const b of document.querySelectorAll("#sel button")) b.classList.toggle("on",b.dataset.l===SEL);
  const u=new URL(location.href); u.searchParams.set("local",SEL); history.replaceState(null,"",u);
}
for(const b of document.querySelectorAll("#sel button")) b.onclick=()=>{SEL=b.dataset.l; pintar();};
pintar();
fetch("tablero-auto/data/ventas_diarias.json?t="+Date.now(),{cache:"no-store"}).then(r=>{
  const lm=r.headers.get("Last-Modified"), t=lm?new Date(lm):new Date();
  const upd=new Intl.DateTimeFormat("es-AR",{timeZone:"America/Argentina/Buenos_Aires",day:"2-digit",month:"2-digit",year:"numeric",hour:"2-digit",minute:"2-digit",hour12:false}).format(t).replace(",", " a las");
  return r.json().then(V=>({V,upd}));
}).then(({V,upd})=>{
  const real={Florida:{},Beccar:{},Paz:{}}; for(const x of V) if(real[x.local] && x.fecha>="2027-01-01" && x.fecha<="2027-01-31") real[x.local][x.fecha]=x.venta;
  DATOS={real}; document.getElementById("upd").textContent="Última actualización: "+upd+" (hora Argentina)"; pintar();
}).catch(()=>{document.getElementById("upd").textContent="No se pudo cargar la venta. Probá recargar la página.";});
</script>
</body></html>
'''
(RAIZ / 'plan-mes-enero.html').write_text(H.replace('__PLAN__', json.dumps(PLAN)), encoding='utf-8')
print('ok plan-mes-enero.html')
