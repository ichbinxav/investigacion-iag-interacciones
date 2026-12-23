"""Comprobaciones en CPU: mochila frente a fuerza bruta, bytes, ida y vuelta del codec a 2-6 bits y restauracion exacta."""
import sys, itertools; sys.path.insert(0, '/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
rng = np.random.default_rng(0)
for t in range(200):
    op = {f'g{j}': [(a, float(rng.normal()), int(rng.integers(-30, 30)) * 2048) for a in (-1, 1, 2)] for j in range(5)}
    tope = int(rng.integers(-20, 20)) * 2048; best = min((sum(o[1] for o in c) for c in itertools.product(*[[(0, 0, 0)] + v for v in op.values()]) if sum(o[2] for o in c) <= tope), default=None)
    if best is None: continue
    ch, v = mochila(op, tope); assert abs(v - best) < 1e-9 and sum(o[2] for k, a in ch.items() for o in op[k] if o[0] == a) <= tope
print('mochila = fuerza bruta en 200 casos')
P = Plan(W / 'cpu'); print('bytes partida (CPU)', P.bytes(P.partida), 'grupos', len(P.g))
b = Banco(P, W / 'cpu/mediciones.jsonl', 'cpu', ventanas={'mini': np.load(W / 'ventanas.npz')['viejas'][:2]})
x = b.cod('model.layers.5.mlp.down_proj.weight', 0, 128, 5)
st = safe_open(b.f, framework='pt'); o = st.get_slice('model.layers.5.mlp.down_proj.weight')[0:128].float().numpy()
for q in range(2, 7):
    y, buf = codec.encode(np.ascontiguousarray(o), q, True, 3); d = codec.decode(buf, q).reshape(y.shape); print('bits', q, 'ida y vuelta', float(np.abs(d - y).max()), 'error relativo', round(float(np.linalg.norm(y - o) / np.linalg.norm(o)), 4))
t = time.time(); b.pon(P.partida); print('cuantizar todo', round(time.time() - t, 1), 's')
ref = {n: w.clone() for n, w in b.w.items()}
ch = {'L05.attn': 1, 'L05.mlp': -1}; q = P.mueve(P.partida, ch); print('delta', P.bytes(q) - P.bytes(P.partida))
print([r.mean() for r in b.lote('mini', P.partida, [P.partida, q, P.mueve(P.partida, {'L07.mlp': 1})], ['partida', 'q', 'L07'])])
assert all(torch.equal(ref[n], w) for n, w in b.w.items()); print('modelo restaurado exacto')
print('lote 1 frente a 8', np.abs(b.eval(b.V['mini'], 1) - b.eval(b.V['mini'], 2)).max())
