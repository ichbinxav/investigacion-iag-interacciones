"""Lee phi.jsonl y da la tabla. Contraste: bajo H0 (la memoria no dice nada del examen) vida propia y vida ajena se pueden permutar en cada familia."""
import sys, os, json, numpy as np, importlib.util
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('t', os.path.join(A, '09_torre.py')); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
R = [json.loads(l) for l in open(sys.argv[1])]; r = np.random.default_rng(1); print(len(R), 'familias; acierto en la vida', round(np.mean([x['vida'] for x in R]), 3)); LV = {}
for n in (12, 24):
    for fam_ in (0, 1):
        z = []
        for _ in range(25):
            rho = r.integers(t.k); f = t.ley(t.pieza(rho, t.MB, r), range(4, 8), r); q = np.unique(np.r_[0, r.integers(0, 49, n - 1)])      # reset + n-1 entradas al azar, como el nucleo
            w = np.zeros(t.k); np.add.at(w, t.fam[rho], 1.); z.append(t.bayes(q, f[q], range(4, 8), w if fam_ else t.U)[2].mean())
        LV[n, fam_] = np.mean(z)
print('liston ideal: sin secreto / con la familia', {n: (round(100 * LV[n, 0], 1), round(100 * LV[n, 1], 1)) for n in (12, 24)})
for n in (12, 24):
    for e in ('misma', 'pieza', 'familia'):
        a = 100 * np.array([x[f'{e}{n}'] for x in R]); d = a[:, 0] - a[:, 1]; g = a[:, 1] - a[:, 2]; ps = np.mean([(d * r.choice([-1, 1], len(d))).mean() >= d.mean() - 1e-9 for _ in range(20000)])
        print(f'n={n} {e:8s} propia {a[:,0].mean():5.1f} ajena {a[:,1].mean():5.1f} nace {a[:,2].mean():5.1f} | cruce J {d.mean():5.1f}±{1.96*d.std(ddof=1)/len(d)**.5:4.1f} p={ps:.4f} | generica {g.mean():5.1f}±{1.96*g.std(ddof=1)/len(d)**.5:4.1f}' + (f' | C2 {a[:,0].mean()-100*LV[n,0]:6.1f}' if e == 'familia' else ''))
