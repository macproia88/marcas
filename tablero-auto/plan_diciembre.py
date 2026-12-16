"""Arma las páginas del plan de venta 14 al 31/12 para los equipos (una por local).

Las páginas leen la venta sola de data/ventas_diarias.json (que actualiza actualizar.py),
así que no hace falta volver a correr esto salvo que cambie el plan (data/plan_dic_14al31.json).
Uso: python3 tablero-auto/plan_diciembre.py
"""
import json, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
PLAN = json.loads((RAIZ / 'tablero-auto/data/plan_dic_14al31.json').read_text(encoding='utf-8'))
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
.ok{color:var(--verde);font-weight:700} .no{color:var(--rojo);font-weight:700}
.vacio{color:#bbb}
.acum{margin-top:18px;border:2px solid var(--osc);border-radius:10px;overflow:hidden}
.acum h2{margin:0;background:var(--osc);color:#fff;font-size:15px;padding:9px 12px}
.acum .fila{display:flex;justify-content:space-between;padding:10px 12px;border-bottom:1px solid #e5ded6;font-size:16px}
.acum .fila:last-child{border-bottom:0;font-size:19px}
.acum .fila b{font-variant-numeric:tabular-nums}
.nota{font-size:12px;color:var(--gris);margin-top:12px;line-height:1.5}
@media (max-width:440px){.wrap{padding:0 6px 24px} td,th{padding-left:3px;padding-right:3px} td{font-size:13.5px} th{font-size:12px}}
</style></head>
<body>
<header><h1>__NOM__</h1><p>Plan de venta del 14 al 31 de diciembre</p></header>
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
<p class="nota">Venta total del día (mostrador + apps), de los cierres de caja. El 25/12 está cerrado.
El día de hoy aparece en amarillo mientras se está vendiendo y no suma al acumulado hasta que cierra.</p>
</div>
<script>
const LOCAL="__LOCAL__";
const PLAN=__PLAN__;
const DIAS=["Domingo","Lunes","Martes","Miércoles","Jueves","Viernes","Sábado"]; const COR=["Dom","Lun","Mar","Mié","Jue","Vie","Sáb"];
const fmt=n=>"$"+Math.round(n).toLocaleString("es-AR");
const dif=n=>(n>=0?"+":"−")+fmt(Math.abs(n));
function hoyAR(){return new Intl.DateTimeFormat("en-CA",{timeZone:"America/Argentina/Buenos_Aires"}).format(new Date());}
function pintar(real,upd){
  const hoy=hoyAR(); let ap=0,ar=0,ult=null,html="";
  for(const [f,p] of PLAN){
    const d=new Date(f+"T12:00:00"); const r=real[f];
    const esHoy=f===hoy, cerrado=r!=null && f<hoy;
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
    document.getElementById("acum-tit").textContent=`Acumulado del 14/12 al ${DIAS[ult.getDay()].toLowerCase()} ${String(ult.getDate()).padStart(2,"0")}/12`;
    document.getElementById("a-plan").textContent=fmt(ap);
    document.getElementById("a-real").textContent=fmt(ar);
    const e=document.getElementById("a-dif"); e.textContent=dif(ar-ap); e.className=ar>=ap?"ok":"no";
  }else{document.getElementById("acum-tit").textContent="Acumulado (todavía no hay días cerrados)";}
  document.getElementById("upd").textContent="Última actualización: "+upd+" (hora Argentina)";
}
fetch("tablero-auto/data/ventas_diarias.json?t="+Date.now(),{cache:"no-store"}).then(r=>{
  const lm=r.headers.get("Last-Modified"); 
  const t=lm?new Date(lm):new Date();
  const upd=new Intl.DateTimeFormat("es-AR",{timeZone:"America/Argentina/Buenos_Aires",day:"2-digit",month:"2-digit",year:"numeric",hour:"2-digit",minute:"2-digit",hour12:false}).format(t).replace(",", " a las");
  return r.json().then(V=>({V,upd}));
}).then(({V,upd})=>{
  const real={}; for(const x of V){ if(x.local===LOCAL && x.fecha>="2026-12-14" && x.fecha<="2026-12-31") real[x.fecha]=x.venta; }
  pintar(real,upd);
}).catch(()=>{document.getElementById("upd").textContent="No se pudo cargar la venta. Probá recargar la página."; pintar({},"—");});
</script>
</body></html>
'''

for L, rows in PLAN.items():
    h = PAGINA.replace('__NOM__', NOM[L]).replace('__LOCAL__', L).replace('__PLAN__', json.dumps(rows))
    (RAIZ / ARCH[L]).write_text(h, encoding='utf-8')
    print('ok', ARCH[L])
