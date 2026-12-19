"""Flanes vendidos por día y por local (código 203 de Maxi Rest), para el plan de venta de diciembre.

Lee data/cierres.json (VENTAS POR ARTICULO de cada cierre de turno) y escribe data/flanes_diarios.json:
  {"base": {...}, "plan": {...}, "dias": {"Florida": {"2026-12-14": 12, ...}, ...}}
- Base ("hoy venden en promedio"): promedio por día con cierre del 16/11 al 13/12/2026 (4 semanas antes del plan).
- Plan por día: promedio x 1,30, redondeado.
Solo cuenta mostrador: los flanes que salen por PedidosYa o Rappi van en el código 202 (genérico) y no se ven.
Lo corre actualizar.py en cada actualización; también se puede correr solo: python3 tablero-auto/flanes.py
"""
import json, pathlib
from collections import defaultdict

DATA = pathlib.Path(__file__).resolve().parent / 'data'
LOCALES = {'fpastas': 'Florida', 'beccar': 'Beccar', 'pastas paz': 'Paz'}
CODIGO = 203
BASE_DESDE, BASE_HASTA = '2026-11-16', '2026-12-13'
SUBA = 0.30


def armar():
    C = json.loads((DATA / 'cierres.json').read_text(encoding='utf-8'))
    uni = defaultdict(float)
    dias = defaultdict(set)
    for c in C:
        L = LOCALES.get(str(c.get('sucursal', '')).strip().lower())
        if not L or not c.get('articulos'):
            continue
        dias[L].add(c['fecha'])
        for a in c['articulos']:
            if a[0] == CODIGO:
                uni[(L, c['fecha'])] += a[3]
    out = {'codigo': CODIGO, 'suba': SUBA, 'base_desde': BASE_DESDE, 'base_hasta': BASE_HASTA,
           'base': {}, 'plan': {}, 'dias': {}}
    for L in ['Florida', 'Beccar', 'Paz']:
        fs = [f for f in dias[L] if BASE_DESDE <= f <= BASE_HASTA]
        prom = sum(uni[(L, f)] for f in fs) / len(fs) if fs else 0
        out['base'][L] = {'dias': len(fs), 'flanes': round(sum(uni[(L, f)] for f in fs)), 'promedio': round(prom, 1)}
        out['plan'][L] = int(prom * (1 + SUBA) + 0.5)
        out['dias'][L] = {f: round(uni[(L, f)]) for f in sorted(dias[L]) if f >= '2026-12-01'}
    (DATA / 'flanes_diarios.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    for L in out['plan']:
        b = out['base'][L]
        print(f"Flanes {L}: hoy {b['promedio']} por día ({b['flanes']} en {b['dias']} días) -> plan {out['plan'][L]} por día")
    return out


if __name__ == '__main__':
    armar()
