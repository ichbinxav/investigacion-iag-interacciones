"""Junta los repartos finales, fija el control principal y guarda su huella antes de abrir el examen."""
import sys; sys.path.insert(0, '/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
P = Plan(W / 'mps'); arr = lambda b: {n: np.array(v, np.int8) for n, v in b.items()}
CAMB = [json.loads(l) for l in open(INT / 'resultados.jsonl')][-1]['sencillo']
A = {'partida': P.partida, 'sencillo': P.mueve(P.partida, CAMB, tope=4)}
c = json.load(open(W / 'controles.json'))['planes']; A.update({k: arr(v['bits']) for k, v in c.items()})
A['rondas'] = arr(json.load(open(W / 'final.json'))['bits'])
if (W / 'tensor_final.json').exists(): A['rondas_tensor'] = arr(json.load(open(W / 'tensor_final.json'))['bits'])
assert all(P.bytes(p) <= P.bytes(A['sencillo']) for k, p in A.items() if k != 'partida') and all((p[EMB] == P.partida[EMB]).all() for p in A.values())
ctl = min(c, key=lambda k: c[k]['ppl_validacion']); assert not (W / 'brazos.json').exists()
json.dump(dict(control_principal=ctl, brazos={k: dict(bytes=P.bytes(p), id=P.id(p), bits={n: v.tolist() for n, v in p.items()}) for k, p in A.items()}), open(W / 'brazos.json', 'w'))
print('control', ctl, {k: (P.bytes(p), P.id(p)) for k, p in A.items()})
