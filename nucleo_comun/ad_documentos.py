"""Asistente documental: ¿qué documentos hay que añadir al contexto para tener toda la evidencia?"""
import gzip, json, math, re, collections
from nucleo import Adaptador

def prepara(banco, tokenizador, salida):           # una vez: tokens de cada documento
    from tokenizers import Tokenizer
    T = Tokenizer.from_file(tokenizador); R = [json.loads(l) for l in gzip.open(banco, 'rt')]; out = []
    for r in R:
        i = {t: j for j, t in enumerate(r['titles'])}; hace = sorted({i[t] for t in r['support']['title'] if t in i})
        out.append(dict(id=r['id'], q=r['question'], t=r['titles'], d=[''.join(s) for s in r['sentences']], hace=hace, prior=sorted({a for a, _ in r['plans']['prior']}),
                        tok=[len(T.encode(t + '\n' + ''.join(s) + '\n').ids) for t, s in zip(r['titles'], r['sentences'])]))
    with gzip.open(salida, 'wt') as f: f.writelines(json.dumps(x) + '\n' for x in out)

pal = lambda s: re.findall(r'\w+', s.lower())
class Documentos(Adaptador):
    nombre = 'asistente documental'
    def __init__(s, ruta):
        s.R = [json.loads(l) for l in gzip.open(ruta, 'rt')]; df = collections.Counter(w for r in s.R for d, t in zip(r['d'], r['t']) for w in set(pal(t + ' ' + d))); N = 10 * len(s.R)
        s.idf = lambda w: math.log(1 + (N - df[w] + .5) / (df[w] + .5)); s.memo = {}
    def pre(s, i):
        if i in s.memo: return s.memo[i]
        r = s.R[i]; D = [pal(t + ' ' + d) for t, d in zip(r['t'], r['d'])]; m = sum(map(len, D)) / len(D); q = set(pal(r['q'])); C = [collections.Counter(d) for d in D]
        b = [sum(s.idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * len(d) / m)) for w in q) for c, d in zip(C, D)]                    # BM25
        tit = [set(pal(re.sub(r'\(.*?\)', '', t))) for t in r['t']]; cubre = lambda j, tx: sum(s.idf(w) for w in tit[j] if w in tx) / (sum(map(s.idf, tit[j])) or 1); W = [set(d) for d in D]
        cita = [[0 if j == k else cubre(j, W[k]) for j in range(len(D))] for k in range(len(D))]; enq = [cubre(j, q) for j in range(len(D))]    # parte del título ya mencionada
        comp = float(bool(q & {'both', 'or', 'same', 'older', 'younger', 'first', 'earlier', 'later'})); tot = sum(s.idf(w) for w in q)
        s.memo[i] = (sorted(range(len(D)), key=lambda j: -b[j]), b, r['tok'], set(r['hace']), cita, enq, comp, q, D, tot); return s.memo[i]
    def cand(s, e):                                # siguiente por BM25 y siguiente por enlace (su título sale en la pregunta o en lo ya leído)
        o, b, _, _, cita, enq, *_ = s.pre(e[0]); top = b[o[0]] + 1e-9; libres = [j for j in o if j not in e[1]]
        en = {j: max([enq[j]] + [cita[k][j] for k in e[1]]) for j in libres}; return libres, en, sorted(libres, key=lambda j: -en[j] - .5 * b[j] / top)
    def inicio(s, caso): return caso, ()
    def acciones(s, e): l, _, p = s.cand(e); t = s.pre(e[0])[2]; return [('enlace', float(t[p[0]])), ('siguiente', float(t[l[0]]))] if l else []
    def aplica(s, e, a): l, _, p = s.cand(e); return e[0], e[1] + ((l if a == 'siguiente' else p)[0],)
    def rasgos(s, e):
        o, b, t, _, cita, enq, comp, q, D, tot = s.pre(e[0]); l, en, p = s.cand(e); top = b[o[0]] + 1e-9; vis = set().union(*[D[k] for k in e[1]]) if e[1] else set()
        v = sorted(en.values(), reverse=True) + [0, 0]
        return (b[l[0]] / top if l else 0, b[p[0]] / top if l else 0, en[p[0]] if l else 0, v[0], v[1], max([en[j] + .5 * b[j] / top for j in l], default=0), sum(x > .9 for x in v), sum(x > .9 for x in enq), comp,
                sum(s.idf(w) for w in q if w in vis) / tot, sum(1 for k in e[1] if enq[k] > .9))
    def fallo(s, e): return float(not s.pre(e[0])[3] <= set(e[1]))
