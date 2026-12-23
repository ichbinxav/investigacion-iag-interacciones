"""Examen unico: 512 ventanas de dev (152-663). No imprime nada por brazo hasta tenerlos todos."""
import sys, contextlib, io; sys.path.insert(0, '/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
import comun
assert not (W / 'examen.json').exists(), 'el examen ya se miro'
J = json.load(open(W / 'brazos.json')); P = Plan(W / 'mps'); X = np.load(W / 'ventanas.npz')['examen']
info = json.load(open(W / 'ventanas.json')); assert hashlib.sha256(np.ascontiguousarray(X).tobytes()).hexdigest() == info['sha256']['examen']
B = Banco(P, W / 'mediciones_examen.jsonl', limite=780, ventanas={'examen': X}); comun.log = lambda *a: None
A = {k: {n: np.array(v, np.int8) for n, v in x['bits'].items()} for k, x in J['brazos'].items()}
for k, p in A.items(): assert P.id(p) == J['brazos'][k]['id'] and P.bytes(p) == J['brazos'][k]['bytes']
E = {}; o = W / 'examen_original.json'
if not o.exists(): json.dump(B.eval(X).tolist(), open(o, 'w'))           # pesos sin comprimir, recien cargados
E['original'] = np.array(json.load(open(o)))
try:
    for k, p in A.items():
        E[k] = B.lote('examen', p, [p], [k])[0]
except SinTiempo: sys.exit(75)
c = J['control_principal']; pares = [('rondas', 'sencillo'), ('rondas', c), ('sencillo', 'partida'), ('rondas', 'partida')]
pares += [(a, b) for a, b in [('una_ronda_nueva', 'sencillo'), ('rondas', 'una_ronda_nueva'), ('rondas', 'una_pasada_extrapolada'), ('rondas', 'una_pasada_medida'), ('una_pasada_medida', 'sencillo'), ('una_pasada_extrapolada', 'sencillo'), ('rondas_tensor', 'rondas'), ('rondas_tensor', 'sencillo'), ('rondas', 'original'), ('sencillo', 'original'), ('partida', 'original')] if a in E and b in E and (a, b) not in pares]
N = P.N; R = dict(control_principal=c, brazos={k: dict(ppl=math.exp(v.mean()), bytes=J['brazos'][k]['bytes'] if k in J['brazos'] else None, bits_por_peso=J['brazos'][k]['bytes'] * 8 / N if k in J['brazos'] else 16.) for k, v in E.items()},
    pares={f'{a} / {b}': dict(cambio_pct=[pct(z) for z in ic(E[a] - E[b])], ventanas_mejor=int((E[a] < E[b]).sum()), n=len(X)) for a, b in pares}, nll={k: v.tolist() for k, v in E.items()})
json.dump(R, open(W / 'examen.json', 'w'), indent=1); print(json.dumps({k: R[k] for k in ('control_principal', 'brazos', 'pares')}, indent=1))
