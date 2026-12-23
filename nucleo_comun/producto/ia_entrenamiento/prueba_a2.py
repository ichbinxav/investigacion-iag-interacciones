import json, time, os, numpy as np
from prueba_a import modelos, secuencia
from sklearn.datasets import load_digits
t0 = time.time(); D = load_digits(); p = np.random.default_rng(0).permutation(1797); a, b = p[:898], p[898:]; out = {}
if os.path.exists('aciertos_a.npz'): z = np.load('aciertos_a.npz'); A, P = z['A'], z['P']
else: A, P = modelos(D.data[a], D.target[a], D.data[b], D.target[b]); np.savez_compressed('aciertos_a.npz', A=A, P=P)
out['s_modelos'] = time.time() - t0; print(out, flush=True)
for esc, M, reps in [('candidatos', A, 30), ('puntos_control', P, 10)]:
    for met in ('todo', 'azar', 'fallos', 'historia', 'signos'):
        t = time.time(); r = np.array([secuencia(M[g.permutation(len(M))] if esc == 'candidatos' else M, met, g) for g in map(np.random.default_rng, range(reps))], float)
        out[f'{esc}/{met}'] = dict(coste=r[:, 0].mean(), min=r[:, 0].min(), max=r[:, 0].max(), malas=int(r[:, 1].sum()), secuencias_con_mala=int((r[:, 1] > 0).sum()), decisiones=reps * (len(M) - 1), por_rechazo=r[:, 2].mean(), rechazos=r[:, 3].mean(), cota=r[:, 4].mean(), perdida_max=int(r[:, 5].max()), s=time.time() - t)
        json.dump(out, open('res_a.json', 'w'), indent=1); print(esc, met, out[f'{esc}/{met}'], flush=True)
print('aciertos', A.mean(1).round(3), P.mean(1).round(3))
