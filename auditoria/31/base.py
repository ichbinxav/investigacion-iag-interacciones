"""Lectura de rondas_05B sin torch ni modelo. Rehace bytes, repartos y mochila con el codigo original (copiado de comun.py)."""
import json, math, hashlib, re, numpy as np
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]; W = RAIZ / 'rondas_05B'; INT = RAIZ / 'intercambios_05B'
_src = open(W / 'comun.py').read(); _t = {'json': json, 'math': math, 'hashlib': hashlib, 'np': np, 'Path': Path, 'BMIN': 2, 'BMAX': 6}
exec(_src[_src.index('class Plan:'):_src.index('class Banco:')], _t); exec(_src[_src.index('def ic('):], _t)
Plan, ic, pct, mochila = (_t[k] for k in ('Plan', 'ic', 'pct', 'mochila'))
P = Plan(W / 'mps'); G = P.g
DB = {(x['particion'], x['id']): x for x in map(json.loads, open(W / 'mediciones.jsonl'))}
CAMB = [json.loads(l) for l in open(INT / 'resultados.jsonl')][-1]['sencillo']
SENC = P.mueve(P.partida, CAMB, tope=4); TOPE = P.bytes(SENC)
nll = lambda part, p: np.array(DB[part, P.id(p)]['nll'])
arr = lambda b: {n: np.array(v, np.int8) for n, v in b.items()}
H = json.load(open(W / 'historia.json')); C = json.load(open(W / 'controles.json')); BR = json.load(open(W / 'brazos.json')); EX = json.load(open(W / 'examen.json'))
bloque = lambda k: int(re.search(r'L(\d\d)', k).group(1))
def elegido(h): return next(c for c in h['candidatos'] if c['regla'] == h['elegido'])
