"""Compara, reparto a reparto, el núcleo 1.1 con la versión 1 y los rivales guardados. Uso: resumen11.py"""
import json, os, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = AQ + '/../../nucleo_comun'
FIJO = dict(votos='ventaja de m votos', selector='un tamaño para todas', documentos='enlace con umbral')
for a, r in (('selector', .02), ('documentos', .02), ('votos', .01)):
    if not os.path.exists(f'{AQ}/{a}_rep.jsonl'): continue
    V = {o['s']: o for o in map(json.loads, open(f'{R}/rep_{a}.jsonl'))}; L = [o for o in map(json.loads, open(f'{AQ}/{a}_rep.jsonl')) if o['s'] in V]
    v = np.array([1 - V[o['s']]['ahorro'] for o in L]); tv = np.array([V[o['s']]['tasa'] for o in L]); q = np.array([V[o['s']]['rivales'][FIJO[a]][0] for o in L]); tq = np.array([V[o['s']]['rivales'][FIJO[a]][1] for o in L])
    print(f'{a}: {len(L)} repartos. Versión 1: coste {v.mean():.4f}, incumple {(tv > r).sum()}. Rival fijo ({FIJO[a]}, todo delta): {q.mean():.4f}, incumple {(tq > r).sum()}')
    def fila(n, x, t): z = x / q; y = x / v; print(f'   {n:26s} coste {x.mean():.4f} incumple {(t > r).sum()} riesgo medio {t.mean():.4f} | /v1 {x.mean()/v.mean():.3f}, más barato en {(y < 1-1e-9).sum()}, igual {(abs(y-1) < 1e-9).sum()} | /rival mediana {np.median(z):.3f} gana {(z < 1-1e-9).sum()} empata {((z >= 1-1e-9) & (z <= 1.03)).sum()} pierde {(z > 1.03).sum()}')
    fila('versión 1', v, tv)
    for n in ('completo', 'mitad propuesta', 'sin propuesta', 'sin dos rasgos', 'propuesta con todo delta'): fila(n, np.array([o[n][0] for o in L]), np.array([o[n][1] for o in L]))
    e = [o['completo'][2] for o in L]; print('   elegida:', {k: e.count(k) for k in set(e)})
