"""Plan diario de diciembre para cubrir la inflación de cada local (31,9%).
Días cerrados: venta de la misma fecha de 2025 × 1,319. Días que faltan: lo que falta para llegar a la meta del mes
(diciembre 2025 × 1,319), repartido según cuánto se vendió esos días en 2025. Así la página del mes y la de los encargados dan lo mismo."""
import json, pathlib, datetime as dt
from zoneinfo import ZoneInfo
D = pathlib.Path(__file__).resolve().parent / 'data'
def planes(archivo='plan_dic_mes.json'):
    M = json.loads((D / archivo).read_text(encoding='utf-8'))
    V = json.loads((D / 'ventas_diarias.json').read_text(encoding='utf-8'))
    hoy = dt.datetime.now(ZoneInfo('America/Argentina/Buenos_Aires')).strftime('%Y-%m-%d')
    out = {}
    for L, m in M.items():
        real = {r['fecha']: r['venta'] for r in V if r['local'] == L and r.get('venta')}
        k = m['meta'] / sum(x[2] or 0 for x in m['dias'])
        cerr = [x for x in m['dias'] if x[0] < hoy]; fal = [x for x in m['dias'] if x[0] >= hoy]
        falta = m['meta'] - sum(real.get(x[0], 0) for x in cerr); w = sum(x[2] or 0 for x in fal)
        dias = [[x[0], round((x[2] or 0) * k / 1000) * 1000] for x in cerr]
        dias += [[x[0], round(max(falta, 0) * (x[2] or 0) / w / 1000) * 1000 if w else 0] for x in fal]
        out[L] = dias
    return out
