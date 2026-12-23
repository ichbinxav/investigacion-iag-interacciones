import gzip, json, hashlib, re, string, numpy as np, pickle, collections
from scipy.stats import mannwhitneyu
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
z = np.load(SC + 'selector_contexto/rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids); Y = z['YD'].astype(int); Q = z['QD']; P = np.load(SC + 'selector_contexto/puntuaciones_doc.npz')
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
D = pickle.load(open('mnpr.pkl', 'rb')); nd = np.bincount(Q, minlength=NQ); need = np.bincount(Q[Y == 1], minlength=NQ)
for d in ('hot', 'wiki'):
    m = (dom == d) & (nd == 10); mn, pr = D['BM25']
    for k in sorted(set(need[m].tolist())):
        mm = m & (need == k); az = 1 - np.prod([(9 - j) / (10 - j) for j in range(k)])
        print('BM25 %s, %d necesarios (n=%d): un necesario en el ULTIMO puesto en %.1f%% (al azar seria %.1f%%) | con puntuacion 0: %.1f%% | DENSO ultimo %.1f%% | PUENTE ultimo %.1f%%' % (d, k, mm.sum(), 100 * (pr[mm] == 10).mean(), 100 * az, 100 * (mn[mm] <= 0).mean(), 100 * (D['DENSO'][1][mm] == 10).mean(), 100 * (D['PUENTE'][1][mm] == 10).mean()))
for n in ('FUERTE', 'PUENTE', 'CLAS', 'DENSO', 'BM25'):
    s = np.clip(P[n].astype(float), 1e-6, 1 - 1e-6); ll = -(Y * np.log(s) + (1 - Y) * np.log(1 - s)); lq = np.bincount(Q, weights=ll, minlength=NQ) / nd; mn, pr = D[n]
    print('%-7s perdida media por pregunta CONF %.4f MED %.4f (Mann-Whitney p=%.3f) | peor puesto CONF vs MED Mann-Whitney p=%.3f | min necesario p=%.3f' % (n, lq[CONF].mean(), lq[MED].mean(), mannwhitneyu(lq[CONF], lq[MED]).pvalue, mannwhitneyu(pr[CONF], pr[MED]).pvalue, mannwhitneyu(mn[CONF], mn[MED]).pvalue))
# MuSiQue BM25
zm = np.load(SC + 'selector_contexto/rasgos_musique.npz'); Ym = zm['YD'].astype(int); Qm = zm['QD']; b = zm['FD'][:, 9]; inim = np.r_[0, np.cumsum(np.bincount(Qm))]; last = 0; zero = 0; n20 = 0
for q in range(len(zm['ids'])):
    a, e = inim[q], inim[q + 1]
    if e - a != 20: continue
    n20 += 1; s = b[a:e]; y = Ym[a:e] == 1; o = sorted(range(20), key=lambda i: (-s[i], i)); rk = np.empty(20, int); rk[o] = np.arange(1, 21); last += rk[y].max() == 20; zero += s[y].min() <= 0
print('MuSiQue BM25: un necesario en el ultimo puesto de 20 en %.1f%% de las preguntas; con puntuacion 0 en %.1f%%' % (100 * last / n20, 100 * zero / n20))
# ruido entre tandas con el MISMO prompt
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
R = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
def lee(p): return {json.loads(l)['id']: json.loads(l) for l in open(p)}
U = lee(SC + 'selector_contexto/gen_UMBRAL.jsonl'); F = lee(SC + 'selector_contexto/gen_FIJO.jsonl'); T = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl')
ok = lambda i, a: float(norm(R[i]['gold']) in norm(a))
ig = [i for i in U if sorted(U[i]['docs']) == sorted(F[i]['docs'])]; print('mismo prompt en UMBRAL y FIJO (mismos documentos): %d preguntas | misma entrada %d | respuesta identica %d (%.0f%%) | mismo acierto %d | acierto UMBRAL %.1f%% FIJO %.1f%%'
      % (len(ig), sum(U[i]['input'] == F[i]['input'] for i in ig), sum(U[i]['answer'] == F[i]['answer'] for i in ig), 100 * np.mean([U[i]['answer'] == F[i]['answer'] for i in ig]), sum(ok(i, U[i]['answer']) == ok(i, F[i]['answer']) for i in ig), 100 * np.mean([ok(i, U[i]['answer']) for i in ig]), 100 * np.mean([ok(i, F[i]['answer']) for i in ig])))
ft = [i for i in F if len(F[i]['docs']) == len(R[i]['titles'])] + [i for i in U if len(U[i]['docs']) == len(R[i]['titles'])]
print('mismo prompt que TODO (se mandan todos los documentos): %d casos | respuesta identica a la de la campana: %d' % (len(ft), sum((F[i] if len(F[i]['docs']) == len(R[i]['titles']) else U[i])['answer'] == T[i]['answer'] for i in ft)))
# en las demas (UMBRAL manda menos que FIJO): acierto
dif = [i for i in U if i not in ig]; print('resto (%d, UMBRAL manda distinto): acierto UMBRAL %.1f%% FIJO %.1f%% | docs UMBRAL %.2f FIJO %.2f' % (len(dif), 100 * np.mean([ok(i, U[i]['answer']) for i in dif]), 100 * np.mean([ok(i, F[i]['answer']) for i in dif]), np.mean([len(U[i]['docs']) for i in dif]), np.mean([len(F[i]['docs']) for i in dif])))
mas = [i for i in U if len(U[i]['docs']) > len(F[i]['docs'])]; men = [i for i in U if len(U[i]['docs']) < len(F[i]['docs'])]
print('UMBRAL manda MAS que FIJO en %d: acierto U %.1f%% F %.1f%% | manda MENOS en %d: acierto U %.1f%% F %.1f%%' % (len(mas), 100 * np.mean([ok(i, U[i]['answer']) for i in mas]), 100 * np.mean([ok(i, F[i]['answer']) for i in mas]), len(men), 100 * np.mean([ok(i, U[i]['answer']) for i in men]), 100 * np.mean([ok(i, F[i]['answer']) for i in men])))
