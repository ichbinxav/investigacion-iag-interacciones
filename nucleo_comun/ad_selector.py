"""Asistente documental, segunda conexión: el selector propio ya entrenado propone cinco tamaños de contexto y el núcleo decide si basta o hay que ampliar."""
import gzip, json, re
from nucleo import Adaptador
ESCALA = ('I', 'F', 'E', 'H', 'prior', 'full')

def prepara(banco, tokenizador, salida):           # una vez: tokens por frase y los planes ya calculados por el selector histórico
    from tokenizers import Tokenizer
    T = Tokenizer.from_file(tokenizador); L = lambda xs: [len(e.ids) for e in T.encode_batch(xs)]
    with gzip.open(salida, 'wt') as f:
        for r in map(json.loads, gzip.open(banco, 'rt')):
            i = {t: j for j, t in enumerate(r['titles'])}; hace = [[i[t], k] for t, k in zip(r['support']['title'], r['support']['sent_id']) if t in i and k < len(r['sentences'][i[t]])]
            f.write(json.dumps(dict(id=r['id'], q=r['question'], t=r['titles'], tx=[''.join(s) for s in r['sentences']], tt=L([t + '\n' for t in r['titles']]), ts=[L(s) for s in r['sentences']], hace=hace, planes=[r['plans'][p] for p in ESCALA])) + '\n')

pal = lambda s: set(re.findall(r'\w+', re.sub(r'\(.*?\)', '', s.lower())))
class Selector(Adaptador):
    nombre = 'asistente documental con selector'
    def __init__(s, ruta):
        s.R = [json.loads(l) for l in gzip.open(ruta, 'rt')]; s.memo = {}
    def pre(s, i):                                 # conjuntos que se van uniendo, su coste y cuánto se citan unos documentos a otros
        if i not in s.memo:
            r = s.R[i]; U = [set()]; [U.append(U[-1] | set(map(tuple, p))) for p in r['planes']]; c = [sum(r['ts'][j][k] for j, k in u) + sum(r['tt'][j] for j in {j for j, _ in u}) for u in U]
            W = [pal(t + ' ' + x) for t, x in zip(r['t'], r['tx'])]; q = pal(r['q']); T = [pal(t) for t in r['t']]; cub = lambda j, w: len(T[j] & w) / max(len(T[j]), 1)
            s.memo[i] = (U, c, {tuple(h) for h in r['hace']}, [[cub(j, w) if j != k else 0 for j in range(len(T))] for k, w in enumerate(W)], [cub(j, q) for j in range(len(T))], float(bool(q & {'both', 'or', 'same', 'older', 'younger', 'first', 'earlier', 'later'})))
        return s.memo[i]
    def inicio(s, caso): return caso, 0
    def acciones(s, e): c = s.pre(e[0])[1]; return [('ampliar', float(c[e[1] + 1] - c[e[1]]))] if e[1] < len(ESCALA) else []
    def aplica(s, e, a): return e[0], e[1] + 1
    def rasgos(s, e):
        U, c, _, cita, enq, comp = s.pre(e[0]); u = U[e[1]]; D = {j for j, _ in u}; fuera = [j for j in range(len(enq)) if j not in D]; sig = c[min(e[1] + 1, len(ESCALA))]
        return (e[1], c[e[1]] / c[-1], sig / c[-1], len(D), len(u), len({j for j, _ in U[5]}), len(U[5]), comp, max([enq[j] for j in fuera], default=0), max([cita[k][j] for k in D for j in fuera], default=0),
                sum(enq[j] > .9 for j in D), sum(enq[j] > .9 for j in fuera), c[1] / c[3], c[3] / c[5])
    def fallo(s, e): U, _, h, *_ = s.pre(e[0]); return float(not h <= U[e[1]])
