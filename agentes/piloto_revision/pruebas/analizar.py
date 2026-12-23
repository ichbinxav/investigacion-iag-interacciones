import json, glob, os, sys, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brutos'); R = {}
for f in sorted(glob.glob(D + '/*.json')): n = os.path.basename(f).rsplit('_', 1)[0]; R.setdefault(n, []).extend(json.load(open(f)))
g = np.random.default_rng(5); sal = {}
def dif(a, b):      # cambio relativo del coste medio, con intervalo por remuestreo de repeticiones
    a, b = np.array(a, float), np.array(b, float); k = g.integers(0, len(a), (4000, len(a))); q = a[k].mean(1) / b[k].mean(1) - 1; return [100 * (a.mean() / b.mean() - 1), *(100 * np.percentile(q, [2.5, 97.5]))]
for n, r in R.items():
    s = sal[n] = dict(reps=len(r), tasa_error=np.mean([x['tasa'] for x in r]), tasa_grave=np.mean([x['grave'] for x in r])); c = {m: [x[m]['coste'] for x in r] for m in ('P', 'L+', 'L', 'A+', 'A', 'L0')}
    print(f"\n{n}: {len(r)} repeticiones; error del sistema {100*s['tasa_error']:.2f} %, grave {100*s['tasa_grave']:.2f} %")
    for m in c:
        s[m] = dict(coste=np.mean(c[m]), errores=np.mean([x[m]['errores'] for x in r]), graves=np.mean([x[m]['graves'] for x in r]), revisados=np.mean([x[m]['revisados'] for x in r]))
        t = f"  {m:3s} coste {s[m]['coste']:7.1f}  errores {s[m]['errores']:6.1f}  graves {s[m]['graves']:5.1f}  revisados {s[m]['revisados']:.0f}"
        if m != 'L0':
            for nom in ('todos', 'graves'):
                z = [x[m]['cert_' + nom] for x in r]; q = np.array([[u < v['real'] for u in v['cotas']] for v in z]).mean(0) * 100; ta = np.array([[u / x[m]['poblacion'] for u in v['cotas']] for x, v in zip(r, z)]); s[m]['falla_' + nom] = q.tolist(); s[m]['cota_' + nom] = (100 * np.median(ta, 0)).tolist()
                t += f" | {nom}: cota falla {'/'.join(f'{y:.1f}' for y in q)} %, cota mediana {'/'.join(f'{100*y:.2f}' for y in np.median(ta, 0))} %, real {100*np.mean([v['real']/x[m]['poblacion'] for x, v in zip(r, z)]):.2f} %"
                if nom == 'graves': s[m]['cumple2'] = (100 * (ta <= .02).mean(0)).tolist(); t += f", cumple el 2 %: {'/'.join(f'{y:.0f}' for y in s[m]['cumple2'])} %"
        else:
            l = np.array([x[m]['limpio'] for x in r]); b = np.array([x[m]['tasa_grave_no_rev'] > .02 for x in r]); s[m].update(limpio=100 * l.mean(), falso_limpio=100 * (l & b).mean(), superan=100 * b.mean(), graves_si_limpio=float(np.mean([x[m]['graves'] for x, y in zip(r, l) if y])) if l.any() else None); t += f" | dice «limpio» {s[m]['limpio']:.0f} %; limpio con graves > 2 %: {s[m]['falso_limpio']:.1f} % (graves > 2 % en {s[m]['superan']:.0f} %); graves que quedan al decir limpio {s[m]['graves_si_limpio']}"
        print(t)
    for a, b in (('P', 'A+'), ('P', 'A'), ('P', 'L'), ('P', 'L+'), ('L+', 'A+'), ('L+', 'L')): s[f'{a} frente a {b}'] = q = dif(c[a], c[b]); print(f'  coste {a} frente a {b}: {q[0]:+.1f} % [{q[1]:+.1f}, {q[2]:+.1f}]')
    if n.startswith('cifar'): C = np.array([x['controles'] for x in r], float); s['sens_controles'] = q = (100 * (C[:, :, 0] / C[:, :, 1]).mean(0)).tolist(); print('  detección media en controles reales / inventados / ya hallados por una persona:', *(f'{x:.1f} %' for x in q), '| orden de las cotas: reales, inventados, ya hallados, sin corregir')
json.dump(sal, open(os.path.join(os.path.dirname(D), 'resumen.json'), 'w'), indent=1, ensure_ascii=False)
