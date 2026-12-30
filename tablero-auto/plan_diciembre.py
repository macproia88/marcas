"""Arma las páginas del plan de venta 14 al 31/12 para los equipos (una por local).

Las páginas leen la venta sola de data/ventas_diarias.json (que actualiza actualizar.py),
así que no hace falta volver a correr esto salvo que cambie el plan (data/plan_dic_14al31.json).
Uso: python3 tablero-auto/plan_diciembre.py
"""
import json, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
import sys; sys.path.insert(0, str(RAIZ / 'tablero-auto'))
from plan_objetivo import planes
PLAN = planes()
NOM = {'Florida': 'La Presumida Florida', 'Beccar': 'La Presumida Beccar', 'Paz': 'Pastas Paz'}
ARCH = {'Florida': 'plan-florida.html', 'Beccar': 'plan-beccar.html', 'Paz': 'plan-paz.html'}

PAGINA = r'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Plan de venta · __NOM__</title>
<style>
:root{--rojo:#B5473A;--osc:#3B2E2A;--verde:#2F6B2F;--gris:#6b6b6b;--fondo:#FAF5EF}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#222;font:16px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:640px;margin:0 auto;padding:0 12px 24px}
header{background:var(--rojo);color:#fff;padding:18px 16px 16px}
header h1{margin:0;font-size:22px} header p{margin:4px 0 0;font-size:14px;opacity:.95}
.selector{display:flex;gap:6px;margin-top:12px}.selector button{flex:1;padding:10px 6px;font:600 15px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;border:2px solid var(--rojo);background:#fff;color:var(--rojo);border-radius:8px;cursor:pointer}.selector button.on{background:var(--rojo);color:#fff}
.upd{font-size:12px;color:var(--gris);text-align:right;padding:6px 4px 0}
table{width:100%;border-collapse:collapse;margin-top:10px;font-variant-numeric:tabular-nums}
th{background:var(--osc);color:#fff;font-size:13px;font-weight:600;padding:9px 6px;text-align:right}
th:first-child{text-align:left}
td{padding:10px 5px;border-bottom:1px solid #e5ded6;text-align:right;font-size:15px;white-space:nowrap}
td:first-child{text-align:left}
td.dia b{display:block;font-size:15px} td.dia span{font-size:12px;color:var(--gris)}
tr.fin td{background:var(--fondo)}
tr.hoy td{background:#FFF6D6}
.meta{font-weight:700;color:var(--rojo)}
.vend td:first-child,.vend th:first-child{text-align:left}
.vend tr.top td{background:#EAF4EC;font-weight:700}
.ok{color:var(--verde);font-weight:700} .no{color:var(--rojo);font-weight:700}
.vacio{color:#bbb}
.acum{margin-top:18px;border:2px solid var(--osc);border-radius:10px;overflow:hidden}
.acum h2{margin:0;background:var(--osc);color:#fff;font-size:15px;padding:9px 12px}
.acum .fila{display:flex;justify-content:space-between;padding:10px 12px;border-bottom:1px solid #e5ded6;font-size:16px}
.acum .fila:last-child{border-bottom:0;font-size:19px}
.acum .fila b{font-variant-numeric:tabular-nums}
.flan{margin-top:22px}
.flan>h2{margin:0 0 4px;font-size:18px;color:var(--osc)}
.flan .resumen{font-size:14px;color:#333;background:var(--fondo);border-radius:8px;padding:10px 12px;margin-top:6px}
.flan .resumen b{color:var(--rojo)}
.nota{font-size:12px;color:var(--gris);margin-top:12px;line-height:1.5}
@media (max-width:440px){.wrap{padding:0 6px 24px} td,th{padding-left:3px;padding-right:3px} td{font-size:13.5px} th{font-size:12px}}
</style></head>
<body>
<header><h1 id="nom">__NOM__</h1><p>Plan de venta del 14 al 31 de diciembre</p></header>
<div class="wrap"><div class="selector" id="sel">
<button data-l="Florida">Florida</button><button data-l="Beccar">Beccar</button><button data-l="Paz">Paz</button>
</div></div>
<div class="wrap">
<div class="upd" id="upd">Cargando la venta…</div>
<table>
<thead><tr><th>Día</th><th>Hay que vender</th><th>Vendimos</th><th>Diferencia</th></tr></thead>
<tbody id="filas"></tbody>
</table>
<div class="acum">
<h2 id="acum-tit">Acumulado</h2>
<div class="fila"><span>Había que vender</span><b id="a-plan">–</b></div>
<div class="fila"><span>Vendimos</span><b id="a-real">–</b></div>
<div class="fila"><span>Diferencia</span><b id="a-dif">–</b></div>
</div>
<div class="flan">
<h2>Flanes</h2>
<div class="resumen" id="f-res">Cargando…</div>
<table>
<thead><tr><th>Día</th><th>Hay que vender</th><th>Vendimos</th><th>Diferencia</th></tr></thead>
<tbody id="f-filas"></tbody>
</table>
<div class="acum">
<h2 id="f-acum-tit">Acumulado de flanes</h2>
<div class="fila"><span>Había que vender</span><b id="f-plan">–</b></div>
<div class="fila"><span>Vendimos</span><b id="f-real">–</b></div>
<div class="fila"><span>Diferencia</span><b id="f-dif">–</b></div>
</div>
</div>
<div class="flan vend">
<h2>Vendedoras</h2>
<div class="resumen" id="v-res">Cargando…</div>
<h3 style="margin:14px 0 0;font-size:15px">Flanes</h3>
<table><thead><tr><th>Vendedora</th><th>Clientes</th><th>Flanes</th><th>Por cliente</th><th>1 cada</th></tr></thead><tbody id="v-flan"></tbody></table>
<h3 style="margin:16px 0 0;font-size:15px">Venta sugestiva</h3>
<table><thead><tr><th>Vendedora</th><th>Clientes</th><th>Sugestivas</th><th>Por cliente</th><th>1 cada</th></tr></thead><tbody id="v-sug"></tbody></table>
</div>
<p class="nota">Venta total del día (mostrador + apps), de los cierres de caja. El 25/12 está cerrado.
El día de hoy aparece en amarillo mientras se está vendiendo y suma al acumulado cuando cierra el local (domingos desde las 14).
Flanes: unidades vendidas en el mostrador (código 203 de Maxi Rest). Los que salen por PedidosYa o Rappi no se pueden contar.
El objetivo sale de pedir lo mismo cada 100 clientes en los 3 locales, con un mínimo de 20 flanes por día.
Vendedoras: informe de venta por empleado de Maxi Rest, solo mostrador (sin pedidos de apps ni descuentos), dividido por los clientes que atendió cada una. Venta sugestiva = todo lo que no es pasta ni comida. Entran las que atendieron un mínimo de clientes en el período; el usuario "Mozo" sin nombre no entra. Se actualiza cada vez que se carga el informe de Maxi.</p>
</div>
<script>
const NOMS={"Florida":"La Presumida Florida","Beccar":"La Presumida Beccar","Paz":"Pastas Paz"};
const PLANES=__PLANES__;
let LOCAL=new URLSearchParams(location.search).get("local")||"__LOCAL__"; if(!PLANES[LOCAL]) LOCAL="__LOCAL__";
let PLAN=PLANES[LOCAL], DATOS=null;
const DIAS=["Domingo","Lunes","Martes","Miércoles","Jueves","Viernes","Sábado"]; const COR=["Dom","Lun","Mar","Mié","Jue","Vie","Sáb"];
const fmt=n=>"$"+Math.round(n).toLocaleString("es-AR");
const dif=n=>(n>=0?"+":"−")+fmt(Math.abs(n));
function hoyAR(){return new Intl.DateTimeFormat("en-CA",{timeZone:"America/Argentina/Buenos_Aires"}).format(new Date());}
function horaAR(){return +new Intl.DateTimeFormat("en-GB",{timeZone:"America/Argentina/Buenos_Aires",hour:"2-digit",hour12:false}).format(new Date());}
function cerro(f,hoy){if(f<hoy) return true; if(f>hoy) return false; return horaAR()>=(new Date(f+"T12:00:00").getDay()===0?14:23);}
function pintar(real,upd){
  const hoy=hoyAR(); let ap=0,ar=0,ult=null,html="";
  for(const [f,p] of PLAN){
    const d=new Date(f+"T12:00:00"); const r=real[f];
    const fc=cerro(f,hoy), esHoy=f===hoy&&!fc, cerrado=r!=null && fc;
    const fin=d.getDay()===0||d.getDay()===6;
    let cls=fin?"fin":""; if(esHoy) cls="hoy";
    let v='<span class="vacio">—</span>', df="";
    if(r!=null){
      v=fmt(r)+(esHoy?'<br><span style="font-size:11px;color:#6b6b6b">en curso</span>':"");
      if(cerrado){df=`<span class="${r>=p?"ok":"no"}">${dif(r-p)}</span>`; ap+=p; ar+=r; ult=d;}
    }
    html+=`<tr class="${cls}"><td class="dia"><b>${COR[d.getDay()]} ${String(d.getDate()).padStart(2,"0")}/12</b></td>`+
          `<td class="meta">${fmt(p)}</td><td>${v}</td><td>${df}</td></tr>`;
  }
  document.getElementById("filas").innerHTML=html;
  if(ult){
    document.getElementById("acum-tit").textContent=`Acumulado del 1/12 al ${DIAS[ult.getDay()].toLowerCase()} ${String(ult.getDate()).padStart(2,"0")}/12`;
    document.getElementById("a-plan").textContent=fmt(ap);
    document.getElementById("a-real").textContent=fmt(ar);
    const e=document.getElementById("a-dif"); e.textContent=dif(ar-ap); e.className=ar>=ap?"ok":"no";
  }else{document.getElementById("acum-tit").textContent="Acumulado (todavía no hay días cerrados)";}
  document.getElementById("upd").textContent="Última actualización: "+upd+" (hora Argentina)";
}
function elegir(L){
  LOCAL=L; PLAN=PLANES[L];
  document.getElementById("nom").textContent=NOMS[L]; document.title="Plan de venta · "+NOMS[L];
  for(const b of document.querySelectorAll("#sel button")) b.classList.toggle("on",b.dataset.l===L);
  const u=new URL(location.href); u.searchParams.set("local",L); history.replaceState(null,"",u);
  pintarFlanes(); pintarVend();
  if(!DATOS) return;
  const real={}; for(const x of DATOS.V){ if(x.local===L && x.fecha>="2026-12-01" && x.fecha<="2026-12-31") real[x.fecha]=x.venta; }
  pintar(real,DATOS.upd);
}
let VEND=null;
function pintarVend(){
  if(!VEND) return;
  const [V,M]=VEND, mes=M["2026-12"]||{}, min=mes.min_tickets||0;
  const c=x=>Number(x).toFixed(1).replace(".",","), p2=x=>Number(x).toFixed(2).replace(".",","), n=x=>Math.round(x).toLocaleString("es-AR");
  const L=V.filter(v=>v.local===LOCAL && !/mozo/i.test(v.vendedora) && v.tickets>=min);
  document.getElementById("v-res").innerHTML=`Del <b>${mes.periodo||"mes en curso"}</b>. Todo en proporción a los clientes que atendió cada una: <b>por cliente</b> 0,50 quiere decir que vende 1 cada 2 clientes. En verde, la que más vende.`;
  const fl=[...L].sort((a,b)=>b.flan_100-a.flan_100);
  document.getElementById("v-flan").innerHTML=fl.map(v=>({...v,x:v.flan_100/100})).map((r,k)=>`<tr class="${k?"":"top"}"><td>${r.vendedora}</td><td>${n(r.tickets)}</td><td>${n(r.x*r.tickets)}</td><td>${p2(r.x)}</td><td>${r.x>0?c(1/r.x)+" clientes":"—"}</td></tr>`).join("")||'<tr><td colspan="5">Sin datos todavía</td></tr>';
  const sg=[...L].sort((a,b)=>b.sug_100-a.sug_100);
  document.getElementById("v-sug").innerHTML=sg.map(v=>({...v,x:v.sug_100/100})).map((r,k)=>`<tr class="${k?"":"top"}"><td>${r.vendedora}</td><td>${n(r.tickets)}</td><td>${n(r.x*r.tickets)}</td><td>${p2(r.x)}</td><td>${r.x>0?c(1/r.x)+" clientes":"—"}</td></tr>`).join("")||'<tr><td colspan="5">Sin datos todavía</td></tr>';
}
Promise.all(["recon_vendedoras","recon_meses"].map(f=>fetch(`tablero-auto/data/${f}.json?t=`+Date.now(),{cache:"no-store"}).then(r=>r.json())))
  .then(x=>{VEND=x;pintarVend();}).catch(()=>{document.getElementById("v-res").textContent="No se pudo cargar el ranking de vendedoras. Probá recargar la página.";});
let FLAN=null;
function pintarFlanes(){
  if(!FLAN) return;
  const hoy=hoyAR(), meta=FLAN.plan[LOCAL], b=FLAN.base[LOCAL], real=FLAN.dias[LOCAL]||{};
  const n=x=>Math.round(x).toLocaleString("es-AR"), dn=x=>(x>=0?"+":"−")+n(Math.abs(x));
  const c=x=>String(x).replace(".",",");
  document.getElementById("f-res").innerHTML=`Hoy vendemos <b style="color:#222">${c(b.promedio)} flanes por día</b> (del 16/11 al 13/12), con unos ${b.clientes} clientes de mostrador por día: `+
    `${c(b.cada100_hoy)} flanes cada 100 clientes.<br>El objetivo para los 3 locales es el mismo: <b>${c(FLAN.cada100)} flanes cada 100 clientes</b> (1 de cada 7). `+
    `Acá son <b>${meta} flanes por día</b>.`;
  let ap=0,ar=0,ult=null,html="";
  for(const [f] of PLAN.filter(x=>x[0]>="2026-12-14")){
    const d=new Date(f+"T12:00:00"), r=real[f], fc=cerro(f,hoy), esHoy=f===hoy&&!fc, cerrado=r!=null&&fc;
    let cls=(d.getDay()===0||d.getDay()===6)?"fin":""; if(esHoy) cls="hoy";
    let v='<span class="vacio">—</span>', df="";
    if(r!=null){ v=n(r)+(esHoy?'<br><span style="font-size:11px;color:#6b6b6b">en curso</span>':"");
      if(cerrado){df=`<span class="${r>=meta?"ok":"no"}">${dn(r-meta)}</span>`; ap+=meta; ar+=r; ult=d;} }
    html+=`<tr class="${cls}"><td class="dia"><b>${COR[d.getDay()]} ${String(d.getDate()).padStart(2,"0")}/12</b></td>`+
          `<td class="meta">${meta}</td><td>${v}</td><td>${df}</td></tr>`;
  }
  document.getElementById("f-filas").innerHTML=html;
  if(ult){
    document.getElementById("f-acum-tit").textContent=`Acumulado de flanes del 14/12 al ${DIAS[ult.getDay()].toLowerCase()} ${String(ult.getDate()).padStart(2,"0")}/12`;
    document.getElementById("f-plan").textContent=n(ap); document.getElementById("f-real").textContent=n(ar);
    const e=document.getElementById("f-dif"); e.textContent=dn(ar-ap); e.className=ar>=ap?"ok":"no";
  }else{document.getElementById("f-acum-tit").textContent="Acumulado de flanes (todavía no hay días cerrados)";
    for(const k of ["f-plan","f-real","f-dif"]) document.getElementById(k).textContent="–";}
}
fetch("tablero-auto/data/flanes_diarios.json?t="+Date.now(),{cache:"no-store"}).then(r=>r.json()).then(F=>{FLAN=F;pintarFlanes();})
  .catch(()=>{document.getElementById("f-res").textContent="No se pudieron cargar los flanes. Probá recargar la página.";});
for(const b of document.querySelectorAll("#sel button")) b.onclick=()=>elegir(b.dataset.l);
elegir(LOCAL);
fetch("tablero-auto/data/ventas_diarias.json?t="+Date.now(),{cache:"no-store"}).then(r=>{
  const lm=r.headers.get("Last-Modified"); 
  const t=lm?new Date(lm):new Date();
  const upd=new Intl.DateTimeFormat("es-AR",{timeZone:"America/Argentina/Buenos_Aires",day:"2-digit",month:"2-digit",year:"numeric",hour:"2-digit",minute:"2-digit",hour12:false}).format(t).replace(",", " a las");
  return r.json().then(V=>({V,upd}));
}).then(({V,upd})=>{
  DATOS={V,upd}; elegir(LOCAL);
}).catch(()=>{document.getElementById("upd").textContent="No se pudo cargar la venta. Probá recargar la página."; pintar({},"—");});
</script>
</body></html>
'''

ARCH['Todos'] = 'plan-diciembre.html'
for L, arch in ARCH.items():
    LL = 'Florida' if L == 'Todos' else L
    h = PAGINA.replace('__NOM__', NOM[LL]).replace('__LOCAL__', LL).replace('__PLANES__', json.dumps(PLAN))
    (RAIZ / arch).write_text(h, encoding='utf-8')
    print('ok', arch)
