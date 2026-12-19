"""Flanes vendidos por día y por local (código 203 de Maxi Rest), para el plan de venta de diciembre.

Lee data/cierres.json (VENTAS POR ARTICULO de cada cierre de turno) y escribe data/flanes_diarios.json:
  {"base": {...}, "plan": {...}, "dias": {"Florida": {"2026-12-14": 12, ...}, ...}}
- Base ("hoy venden en promedio"): promedio por día con cierre del 16/11 al 13/12/2026 (4 semanas antes del plan).
- Plan por día: misma cantidad de flanes cada 100 clientes en los 3 locales, con piso de 20 por día.
  El local con menos clientes de mostrador (Beccar) queda en 20 y los otros en proporción a sus clientes.
Solo cuenta mostrador: los flanes que salen por PedidosYa o Rappi van en el código 202 (genérico) y no se ven.
Lo corre actualizar.py en cada actualización; también se puede correr solo: python3 tablero-auto/flanes.py
"""
import json, pathlib
from collections import defaultdict

DATA = pathlib.Path(__file__).resolve().parent / 'data'
LOCALES = {'fpastas': 'Florida', 'beccar': 'Beccar', 'pastas paz': 'Paz'}
CODIGO = 203
BASE_DESDE, BASE_HASTA = '2026-11-16', '2026-12-13'
MINIMO = 20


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
    V = json.loads((DATA / 'ventas_diarias.json').read_text(encoding='utf-8'))
    cli = {}
    for L in ['Florida', 'Beccar', 'Paz']:
        r = [x for x in V if x['local'] == L and BASE_DESDE <= x['fecha'] <= BASE_HASTA and x.get('tickets_mostrador')]
        cli[L] = sum(x['tickets_mostrador'] for x in r) / len(r) if r else 0
    cada100 = MINIMO / min(c for c in cli.values() if c) * 100  # flanes cada 100 clientes para que el más chico llegue a 20
    out = {'codigo': CODIGO, 'minimo': MINIMO, 'cada100': round(cada100, 1), 'base_desde': BASE_DESDE, 'base_hasta': BASE_HASTA,
           'base': {}, 'plan': {}, 'dias': {}}
    for L in ['Florida', 'Beccar', 'Paz']:
        fs = [f for f in dias[L] if BASE_DESDE <= f <= BASE_HASTA]
        prom = sum(uni[(L, f)] for f in fs) / len(fs) if fs else 0
        out['base'][L] = {'dias': len(fs), 'flanes': round(sum(uni[(L, f)] for f in fs)), 'promedio': round(prom, 1),
                          'clientes': round(cli[L]), 'cada100_hoy': round(prom / cli[L] * 100, 1) if cli[L] else 0}
        out['plan'][L] = max(MINIMO, int(cli[L] * cada100 / 100 + 0.5))
        out['dias'][L] = {f: round(uni[(L, f)]) for f in sorted(dias[L]) if f >= '2026-12-01'}
    (DATA / 'flanes_diarios.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    for L in out['plan']:
        b = out['base'][L]
        print(f"Flanes {L}: {b['clientes']} clientes/día, hoy {b['promedio']} por día ({b['cada100_hoy']} c/100) -> plan {out['plan'][L]} por día ({out['cada100']} c/100)")
    return out


if __name__ == '__main__':
    armar()
