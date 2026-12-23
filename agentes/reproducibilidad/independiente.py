"""Rival fuerte: cuentas propias desde los datos brutos, sin importar nada de los programas originales.
Remuestreo propio (semilla 20261223, 20.000 replicas) + intervalo normal. Criterio en CRITERIO.md."""
import json, gzip, csv, re, string, hashlib, math, itertools, unicodedata, numpy as np
from pathlib import Path
M = Path(__file__).resolve().parent; R = M.parent.parent; S = Path('/private/tmp/claude-501/s/042050857586/scratchpad')
C = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a'); J = lambda p: json.load(open(R / p)); JL = lambda p: [json.loads(l) for l in open(p) if l.strip()]
O = []; pct = lambda z: 100 * math.expm1(z)
def anota(prueba, que, mio, pub, ic=None, ic_pub=None, ic_an=None, tol=1e-6):
    rel = abs(mio - pub) / max(abs(pub), 1e-12); e = {}
    if ic is not None: w = ic_pub[1] - ic_pub[0]; e = dict(ic_propio=[round(x, 4) for x in ic], ic_publicado=[round(x, 4) for x in ic_pub], ic_normal=[round(x, 4) for x in ic_an], extremo_max_pct_anchura=round(100 * max(abs(a - b) for a, b in zip(ic, ic_pub)) / w, 2), normal_max_pct_anchura=round(100 * max(abs(a - b) for a, b in zip(ic_an, ic_pub)) / w, 2), mismo_signo=(ic[0] > 0) == (ic_pub[0] > 0) and (ic[1] < 0) == (ic_pub[1] < 0))
    ok = rel < tol and (not e or (e['extremo_max_pct_anchura'] <= 5 and e['mismo_signo'])); O.append(dict(prueba=prueba, que=que, propio=mio, publicado=pub, dif_rel=rel, **e, casa=bool(ok)))
    print(f"{'BIEN ' if ok else 'OJO  '} {prueba:22s} {que:42s} {mio:.6g} | {pub:.6g}", '' if not e else f"| IC {e['ic_propio']} pub {e['ic_publicado']} normal {e['ic_normal']} | extremo {e['extremo_max_pct_anchura']} %, normal {e['normal_max_pct_anchura']} % de la anchura", flush=True)
def estrat(d, g=None, alfa=.05):
    """media con el mismo peso por grupo; devuelve media, IC por remuestreo, IC normal"""
    d = np.asarray(d, 'd'); g = np.zeros(len(d), int) if g is None else np.asarray(g); r = np.random.default_rng(20261223); U = np.unique(g); m = v = 0; s = 0
    for u in U:
        x = d[g == u]; m += x.mean() / len(U); v += x.var(ddof=1) / len(x) / len(U) ** 2; s = s + np.concatenate([x[r.integers(0, len(x), (1000, len(x)))].mean(1) for _ in range(20)]) / len(U)
    from statistics import NormalDist; z = NormalDist().inv_cdf(1 - alfa / 2)
    return m, np.quantile(s, [alfa / 2, 1 - alfa / 2]), (m - z * v ** .5, m + z * v ** .5)
def pp(prueba, que, d, pub, g=None, tol=1e-6): m, q, a = estrat(d, g); anota(prueba, que, pct(m), pub[0], [pct(x) for x in q], pub[1:], [pct(x) for x in a], tol)

# 1 combinado
z = np.load(R / 'combinado_05B/resultados.npz'); a = J('combinado_05B/analisis.json')['examen']; L = z['examen.idioma']; f = lambda b: z['examen.nll.' + b].astype('d').mean(1)
for x, y in (('ambos', 'actual'), ('ambos', 'gptq'), ('vocab', 'actual')): pp('combinado', f'{x} frente a {y}', f(x) - f(y), a[f'todos.{x}-{y}'], L)
# 2 compensacion
f = lambda b: np.load(R / f'compensacion_05B/resultados/sellado/{b}.npy'); a = J('compensacion_05B/analisis.json')['contrastes']
for x, y in (('comp3', 'codec3'), ('comp4', 'codec4'), ('comp4', 'gptq_of')): k = a[f'{x} frente a {y}']; pp('compensacion', f'{x} frente a {y}', f(x) - f(y), [k['cambio'], *k['ic']])
# 3 textos nuevos: se compara con el texto impreso (2 decimales)
T = J('compensacion_05B/textos_nuevos/textos.json'); D = R / 'compensacion_05B/textos_nuevos'; txt = (D / 'analisis_f.txt').read_text().split('## ')[1]
parte = np.array([t['parte'] for t in T]); idi = np.array([t['idioma'] for t in T]); k = parte == 'examen'
for b in ('wiki/comps3', 'tres/comps3', 'tres/comps4', 'tres/gptqf4'):
    n = [float(v) for v in re.search(re.escape(b) + r'\s+PPL \S+ frente al original (\S+) \[(\S+), (\S+)\]', txt).groups()]; d = np.load(D / b.replace('/', '/sellado/').__add__('.npy')) - np.load(D / 'wiki/sellado/orig.npy'); pp('textos_nuevos', b + ' frente al original', d[k], n, idi[k], tol=.006 / abs(n[0]))
# 4 exl3: razon de KL, IC por remuestreo propio y por metodo delta
T = J('exl3_05B/textos.json'); a = J('exl3_05B/resultados/analisis.json'); X = {b: np.load(R / f'exl3_05B/resultados/sellado/{b}.npy')[0] for b in ('comps3', 'exl3_3', 'comps4', 'exl3_4')}; r = np.random.default_rng(20261223)
for b in '34':
    G = [np.array([i for i, t in enumerate(T) if t['parte'] == 'examen' and t['idioma'] == l]) for l in ('en', 'es', 'zh')]; u, v = X['comps' + b], X['exl3_' + b]; mu, mv = (np.mean([w[g].mean() for g in G]) for w in (u, v)); q = 0; B = [g[r.integers(0, len(g), (20000, len(g)))] for g in G]
    q = np.quantile(np.mean([u[i].mean(1) for i in B], 0) / np.mean([v[i].mean(1) for i in B], 0), [.025, .975]); se = sum(((u - mu / mv * v)[g]).var(ddof=1) / len(g) / 9 for g in G) ** .5 / mv; p = a[f'examen comps{b}/exl3_{b}']; anota('exl3', f'razon de KL a {b} bits', mu / mv, p['razon'], q, p['ic'], (mu / mv - 1.96 * se, mu / mv + 1.96 * se))
# 5 intercambios: IC y ademas rehacer la eleccion de los conjuntos
I = JL(R / 'intercambios_05B/resultados.jsonl'); e = I[-1]
for k, p in e['cambio_pct'].items(): x, y = k.split(' frente a '); pp('intercambios', k, np.array(e['nll'][x]) - np.array(e['nll'][y]), p)
son = {(s['grupo'], 1): (s['d_lnppl'], s['d_bytes']) for s in JL(R / 'intercambios_05B/sondas_paso_bloque_b3_m15.jsonl')}; son.update({(s['grupo'], -1): (s['d'], s['bytes']) for s in I if s['tipo'] == 'bajada'})
sube = sorted((d / b, d, b, g) for (g, s), (d, b) in son.items() if s == 1 and b > 0 and d < 0); baja = sorted((-d / b, d, b, g) for (g, s), (d, b) in son.items() if s == -1)[:12]; K = {}
for n in range(1, 7):
    for c in itertools.combinations(baja, n):
        ch = {x[3]: -1 for x in c}; libre = -sum(x[2] for x in c); su = sum(x[1] for x in c)
        for _, d, b, g in sube:
            if g not in ch and b <= libre: ch[g] = 1; libre -= b; su += d
        K[tuple(sorted(ch.items()))] = su
top = sorted(K, key=K.get)[:12]; con = [s for s in I if s['tipo'] == 'conjunto']; ig = sum(dict(t) == c['cambios'] for t, c in zip(top, con)); anota('intercambios', 'conjuntos elegidos iguales, de 12', ig, 12)
anota('intercambios', 'el sencillo es el de menor suma (1=si)', int(dict(top[0]) == e['sencillo']), 1); anota('intercambios', 'el conjunto es el mejor medido (1=si)', int(con[int(np.argmin([c['real'] for c in con]))]['cambios'] == e['conjunto']), 1)
# 6 rondas, desde las mediciones sueltas y no desde examen.json
a = J('rondas_05B/examen.json'); n = {x['etiqueta']: np.array(x['nll']) for x in JL(R / 'rondas_05B/mediciones_examen.jsonl')}
o = J('rondas_05B/examen_original.json'); n['original'] = np.array(o['nll'] if isinstance(o, dict) else o)
for x, y in (('rondas', 'una_pasada_medida'), ('rondas', 'sencillo'), ('rondas', 'original')): pp('rondas', f'{x} frente a {y}', n[x] - n[y], a['pares'][f'{x} / {y}']['cambio_pct'])
# 7 vectores
a = J('vectores_05B/out/examen.json')['pares']; f = lambda b: np.array(J(f'vectores_05B/out/ppl_dev_152_512_{b}.json')['nll'])
for x, y in (('rej64_b2', 'codec_b2'), ('rej256_b2', 'codec_b2'), ('rej64_b3', 'codec_b3'), ('aqlm_b2', 'codec_b2')): pp('vectores', f'{x} frente a {y}', f(x) - f(y), a[f'{x} / {y}']['cambio_pct'])
# 8 WL27: comparo con el texto impreso
z = np.load(R / 'wl27_prueba/resultados_nuevos.npz'); g = np.array([x['idioma'] for x in J('wl27_prueba/nuevos.json')]); txt = (R / 'wl27_prueba/analisis_nuevos.txt').read_text()
for l in ('en', 'es', 'ko', 'hi'):
    s = txt.split(f'\n{l}  ')[1].split('\n\n')[0]; k = g == l; q = lambda b: z['nll_' + b][k].astype('d').mean(1)
    n = [float(v) for v in re.search(r'WL27 .*cambio (\S+)% \[(\S+), (\S+)\]', s).groups()]; pp('wl27', f'{l}: WL27 frente al original', q('wl27') - q('fp16'), n, tol=.006 / abs(n[0]))
    n = [float(v) for v in re.search(r'WL27 frente a Q5_K: (\S+)% \[(\S+), (\S+)\]', s).groups()]; pp('wl27', f'{l}: WL27 frente a Q5_K', q('wl27') - q('q5k'), n, tol=.006 / abs(n[0]))
# 9 WL28: KL media con el mismo peso por idioma, y PPL
z = np.load(R / 'wl28_salida/resultados3.npz'); txt = (R / 'wl28_salida/veredicto3.txt').read_text().split('## SEIS IDIOMAS CALIBRADOS')[1].split('\n##')[0]; six = ('en', 'es', 'zh', 'ko', 'ar', 'hi')
for b in ('mix_337', 'mix_330', 'q5', 'q5im', 'q6im'):
    s = re.search(rf'^{b} .*$', txt, re.M).group(); kl = float(re.search(r'KL x1000 (\S+)', s).group(1)); mio = 1000 * np.mean([z['kl_' + b][z['idioma'] == l].mean() for l in six]); anota('wl28', b + ': KL x1000', mio, kl, tol=.006 / kl)
    n = float(re.search(r'original (\S+?)%', s).group(1)); mio = pct(np.mean([(z['nll_' + b].astype('d') - z['nll_orig'])[z['idioma'] == l].mean() for l in six])); O.append(dict(prueba='wl28', que=b + ': cambio de PPL %', propio=mio, publicado=n, casa=bool(abs(mio - n) < .0051))); print('BIEN ' if abs(mio - n) < .0051 else 'OJO  ', 'wl28', b, 'PPL', round(mio, 4), n)
# 10 campana de 4 bits
rj = lambda b: J(f'campana_4bits/test/{b}/result.json'); x, y = rj('b2.5-m15'), rj('b4-m31'); m, q, a = estrat(np.array(x['raw_window_nll']) - np.array(y['raw_window_nll'])); anota('campana_4bits', '2,5 bits frente a 4 bits', pct(m), 276.6877422106596, [pct(v) for v in q], [267.69, 285.91], [pct(v) for v in a], 1e-5)
# 11 contra el estandar (IC de Bonferroni con M=23)
E = S / 'decisivo/ejecuciones' if (S / 'decisivo/ejecuciones').exists() else M / 'rescate/decisivo/ejecuciones'; a = J('codec_contra_estandar/artefactos/analisis.json')['tabla_principal']; f = lambda b: np.load(E / b / 'nll_por_ventana.npy')[:, 3]
def mas_ancho(d, alfa, bl=8):   # regla publicada: el extremo mas desfavorable de cuatro intervalos (t, remuestreo suelto, bloques moviles de n^(1/3)=8, normal con n efectivo)
    from scipy.stats import t as T_; r = np.random.default_rng(20261223); n = len(d); m, q, _ = estrat(d, alfa=alfa); h = T_.ppf(1 - alfa / 2, n - 1) * d.std(ddof=1) / n ** .5
    b = np.concatenate([d[(r.integers(0, n - bl + 1, (1000, n // bl))[..., None] + np.arange(bl)).reshape(1000, -1)].mean(1) for _ in range(20)]); b = np.quantile(b, [alfa / 2, 1 - alfa / 2]); x = d - d.mean(); rho = []
    for k in range(1, 51):
        c = (x[:-k] @ x[k:]) / (x @ x)
        if c <= 0: break
        rho.append(c)
    from statistics import NormalDist; e = NormalDist().inv_cdf(1 - alfa / 2) * d.std(ddof=1) / (n / (1 + 2 * sum(rho))) ** .5
    return m, (min(q[0], m - h, b[0], m - e), max(q[1], m + h, b[1], m + e)), q
for b in ('codec5', 'q5k', 'codec4', 'q4k'): m, q, h = mas_ancho(f(b) - f('control_r1'), .05 / 23); anota('codec_contra_estandar', f'{b} frente a bf16', pct(m), a[b]['degradacion_pct'], [pct(v) for v in q], a[b]['ic_degradacion_pct'], [pct(v) for v in h])
# 12 vocabulario
g = {r['name']: r for r in J('resultados_vocabulario_05B/grid_test.json')['results']}; md = (R / 'resultados_vocabulario_05B/analisis_grid.md').read_text().split('## Particion TEST')[1]
for b in ('escalar_4', 'trellis_4', 'trellis_6'): n = float(re.search(rf'\| {b} \|.*', md).group().split('|')[8]); mio = 100 * (g[b]['ppl'] / g['ref_bf16']['ppl'] - 1); anota('vocabulario', f'{b}: cambio de PPL %', mio, n, tol=.006 / n)
# 13 politicas, con mi propia normalizacion de texto (NFKC, sin puntuacion Unicode, sin articulos)
B = {s['id']: s for s in map(json.loads, gzip.open(C / 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt'))}; ids = sorted(B, key=lambda i: hashlib.sha256(('LXVIII-20261222-' + i).encode()).hexdigest())[:350]
def N1(t): t = ''.join(' ' if unicodedata.category(c)[0] == 'P' else c for c in unicodedata.normalize('NFKC', t).lower()); return ' '.join(w for w in t.split() if w not in ('a', 'an', 'the'))
def N2(t): return ' '.join(re.sub(r'\b(a|an|the)\b', ' ', ''.join(c for c in t.lower() if c not in string.punctuation)).split())
pub = {x['method']: x for x in JL(R / 'politicas_contexto/resultados/resumen.jsonl')}; camp = C / 'outputs/Benchmarks/Mac_Qwen/Interacciones'; tabla = {}
def lee(m):
    p = R / f'politicas_contexto/resultados/{m}.jsonl'; d = {x['id']: x for x in JL(p)} if p.exists() else {}
    return d if len(d) >= 350 else {x['id']: x for x in JL(camp / f'{m}.jsonl')}
F = lee('full')
for m in pub:
    d = lee(m); c = {}
    for nom, N in (('mia', N1), ('suya', N2)): v = np.array([N(B[i]['gold']) in N(d[i]['answer']) if N(B[i]['gold']) else False for i in ids]); w = np.array([N(B[i]['gold']) in N(F[i]['answer']) if N(B[i]['gold']) else False for i in ids]); c[nom] = (int(v.sum()), int((v & ~w).sum()), int((w & ~v).sum()))
    tabla[m] = dict(publicado=pub[m]['cont'], misma_regla=c['suya'][0], otra_normalizacion=c['mia'][0], ganadas_perdidas=c['suya'][1:])
    if m in ('full', 'I', 'C', 'A', 'bm25_docs', 'A_tfidf'): anota('politicas', f'{m}: aciertos de 350', c['suya'][0], pub[m]['cont'])
print('politicas, todas:', tabla); O.append(dict(prueba='politicas', que='las 22, con dos normalizaciones', tabla=tabla, casa=all(t['publicado'] == t['misma_regla'] for t in tabla.values())))
# 14 tres ideas: tabla de KL y -37 %
for K, n in ((1000, .0177), (5000, .0106), (15000, .0047), (47520, .0011)): z = np.load(R / f'tres_ideas/res_{K}.npz'); anota('tres_ideas', f'{K} filas: KL', z['individual'][0].mean(), n, tol=.00006 / n)
z = np.load(R / 'tres_ideas/res_15000.npz'); u, v = z['individual'][0], z['q5k'][0]; i = np.random.default_rng(20261223).integers(0, 10, (20000, 10)); q = np.quantile(u[i].mean(1) / v[i].mean(1), [.025, .975]); print('tres_ideas 15000/q5k', 100 * (u.mean() / v.mean() - 1), 100 * (q - 1), 'gana', (u < v).sum(), 'conjunta', z['conjunta'][0].mean(), 'individual', z['individual'][0].mean(), 'q5k', v.mean(), 'wl27', z['wl27_archivo'][0].mean())
O.append(dict(prueba='tres_ideas', que='308 MB frente a Q5_K', propio=100 * (u.mean() / v.mean() - 1), publicado=-37, ic_propio=(100 * (q - 1)).tolist(), ic_publicado=[-56, -13], gana=int((u < v).sum()), casa=bool(abs(100 * (u.mean() / v.mean() - 1) + 37) < .51)))
# 15 votos: rehago votos.npz desde el CSV publico y repito a mano un caso
c = S / 'cifar10h/datos/cifar10h-raw.csv'; F = [(int(r['annotator_id']), int(r['cifar10_test_test_idx']), int(r['chosen_label']), int(r['true_label'])) for r in csv.DictReader(open(c)) if r['is_attn_check'] == '0']; Q = np.array(F).T; z = np.load(S / 'cifar10h/votos.npz')
ig = all(np.array_equal(Q[i], z[k]) for i, k in enumerate('AILT')); ord_ = np.lexsort(Q[::-1]); o2 = np.lexsort([z[k] for k in 'TLIA']); ig2 = all(np.array_equal(Q[i][ord_], z[k][o2]) for i, k in enumerate('AILT')); print('votos.npz rehecho desde el CSV:', ig, '| mismos datos en otro orden:', ig2, Q.shape)
anota('votos', 'votos.npz = CSV sin controles (1=si)', int(ig2), 1); anota('votos', 'votos', Q.shape[1], 514200)
quien = [[] for _ in range(2571)]; [quien[a].append((i, l)) for a, i, l, _ in F]; tot = np.zeros((10000, 10), int); np.add.at(tot, (Q[1], Q[2]), 1)
def simula(orden, rondas):
    # cada ronda compra ceil(2571/rondas) encargos que aun contienen alguna imagen sin decidir; el resto se cancela
    t = math.ceil(2571 / rondas); C_ = np.zeros((10000, 10), int); queda = tot.sum(1); cola = list(orden); n = 0
    while cola:
        s = np.sort(C_, 1); dec = s[:, 9] - s[:, 8] > queda; sirve = [a for a in cola if any(not dec[i] for i, _ in quien[a])]; fuera = set(cola) - set(sirve)
        for a in fuera:
            for i, _ in quien[a]: queda[i] -= 1
        for a in sirve[:t]:
            for i, l in quien[a]: C_[i, l] += 1; queda[i] -= 1
        n += len(sirve[:t]); cola = sirve[t:]
    return n
reg = J('votos_cifar10h/resultados.json')
for q in (5, 10, 20): anota('votos', f'encargos comprados con {q} rondas, por id', simula(range(2571), q), reg[f'A.{q}']['id'])
# 16 WL27 sirviendo: memoria y velocidad. La publicada junta las tres rondas (sin los 4 primeros pasos) y toma una sola mediana
s = JL(R / 'wl27_prueba/servir.jsonl')
for m, pb in (('fp16', (199, 935, 5704, 6709)), ('wl27', (192, 1006, 4966, 5971)), ('int4', (176, 944, 4882, 5887))):
    x = [t for t in s if t['modo'] == m]; me = lambda v: float(np.median(v)); junt = [me(sum([t[k]['crudo'][4:] for t in x], [])) for k in ('B1', 'B16')]; mm = [me([t[k]['ms_por_paso'] for t in x]) for k in ('B1', 'B16')]; mem = [me([t[k]['MB_sirviendo'] for t in x]) for k in ('B1', 'B16')]
    print('servir', m, 'todos los pasos juntos', junt, 'mediana de las tres medianas', mm, 'MB', mem, 'publicado', pb); O.append(dict(prueba='wl27', que=f'servir {m}: ms (1 y 16) y MB', pasos_juntos=junt, mediana_de_medianas=mm, memoria=mem, publicado=pb, casa=all(abs(a - b) <= .51 for a, b in zip(junt + mem, pb))))
json.dump(O, open(M / 'salidas/independiente.json', 'w'), indent=1, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, 'item') else str(x)); v = [x['casa'] for x in O if x['casa'] is not None]; print('CASAN', sum(v), 'de', len(v))
