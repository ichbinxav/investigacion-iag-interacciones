"""Compara los JSON historicos con los reejecutados (sin tiempos) y dos cuentas sueltas de Q21 y Q26."""
import json, glob, os, random
A = '/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals/'; B = '/private/tmp/claude-501/s/366774785156/scratchpad/corre/PHI_RESEARCH/results/original_runs/'
def dif(x, y, k=''):
    if isinstance(x, dict): return [z for q in set(x) | set(y) if 'sec' not in q and 'time' not in q for z in dif(x.get(q), y.get(q), k+'/'+q)]
    if isinstance(x, list): return [z for i, (p, q) in enumerate(zip(x, y)) for z in dif(p, q, f'{k}[{i}]')]+([k+' largo'] if len(x) != len(y) else [])
    return [] if x == y else [(k, x, y)]
for f in sorted(glob.glob(A+'*_results.json')):
    n = os.path.basename(f); g = B+n; print(n, dif(json.load(open(f)), json.load(open(g))) or 'igual' if os.path.exists(g) else 'NO REEJECUTADO')
fallos = [os.path.basename(f) for f in glob.glob(B+'*.log.json') if json.load(open(f)).get('returncode')]; print('ejecuciones fallidas:', fallos)
q = json.load(open(A+'iag_q21_results.json')); print('Q21:', [(d.get('q'), d.get('queries'), d.get('errors'), round(d['queries']/325000-1, 3)) for d in (q if isinstance(q, list) else q.get('results', []))])
