"""Una maquina vive una vida de practica. Uso: vida.py vida maquina n_mundos carpeta [con|sin]
Una linea JSON por mundo; cada dos mundos guarda la maquina, y si se corta sigue desde ahi."""
import sys, os, json, pickle, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundos_practica as W, examinador as X; from motor import Maquina
v, modo, n, D = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]; q = sys.argv[5] if len(sys.argv) > 5 else 'con'; T, L, _ = W.vida(v, n, q == 'con')
os.makedirs(D, exist_ok=True); f, g = f'{D}/vida_{v}_{modo}_{q}.jsonl', f'{D}/maq_{v}_{modo}_{q}.pkl'; m, k0 = pickle.load(open(g, 'rb')) if os.path.exists(g) else (Maquina(modo, 4242), 0)
if modo == 'referencia' and k0 == 0: m.toma(L)
F = open(f).read().splitlines()[:k0] if k0 else []; open(f, 'w').write(''.join(x + '\n' for x in F)); t0 = time.time()
for k in range(k0, n):
    r, m = X.mundo(m, T[k], (v, k), vive=True); r.update(k=k, tipo=T[k]['tipo'], eps=T[k]['mundo'].eps, piezas=len(m.lib), fam=[h[0][1] for t, h in m.H.items() if t[0] in T[k]['acciones_ajenas']], t=round(time.time() - t0))
    open(f, 'a').write(json.dumps(r) + '\n')
    if (k + 1) % 2 == 0 or k + 1 == n: pickle.dump((m, k + 1), open(g + '.tmp', 'wb')); os.replace(g + '.tmp', g)
