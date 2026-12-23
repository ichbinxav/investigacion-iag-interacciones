"""Comprobaciones independientes del árbitro. Solo lee resultados ajenos; guarda según sale."""
import json, math, numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
sal = open('comprueba.jsonl', 'w')
def pon(**d): s = json.dumps(d, default=float, ensure_ascii=False); print(s, flush=True); sal.write(s + '\n'); sal.flush()
kl = lambda a, b: (a*math.log(a/b) if a else 0) + (1-a)*math.log((1-a)/(1-b))
need = lambda r, d: math.ceil(math.log(d)/math.log1p(-r))
# 1. menosdatos: mínimos sin fallos; propuesta buena y mala
for r in (.01, .02):
    pon(q='minimos', r=r, nucleo=math.ceil(need(r, .05/3)/.45), propuesta=need(r, .0125), una=need(r, .05), propuesta_mala={M: need(r, .0125/(M-1)) for M in (14, 32, 52)}, todas={M: need(r, .05/M) for M in (14, 32, 52)})
# curvas: coste y error
for a in ('documentos', 'selector', 'votos'):
    c = json.load(open(f'../nucleo_menosdatos/curva_{a}.json'))['curva']
    for e, v in c.items(): pon(q='curva', app=a, casos=e, **{k[:22]: (round(x['coste_medio'], 3), round(x['error'], 3), x['rep'], x['incumplen_en_poblacion']) for k, x in v.items()})
# 2. alarma: techo de detección con m*KL y contraejemplo con auditoría variable
for r in (.01, .02):
    q = 2*r; pon(q='techo 250', r=r, beta=brentq(lambda b: kl(b, .05)-250*kl(q, r), .051, .9999))
def secuencial(r, q, th, Bajo, T=5000):
    """Audita seguido desde el inicio de cada tramo de T casos; abandona hasta el tramo siguiente si parece bueno; avisa si dP_q/dP_r >= 20."""
    a1, a0 = math.log(q/th), math.log((1-q)/(1-th)); b1, b0 = math.log(q/r), math.log((1-q)/(1-r)); o = {}
    for nom, p in (('habitual', th), ('limite', r), ('cambio', q)):
        P = np.zeros(400); P[0] = 1; al = au = 0.; s = np.arange(400)
        for n in range(1, T+1):
            au += P.sum(); N = P*(1-p); N[1:] += P[:-1]*p; f = s*b1+(n-s)*b0 >= math.log(20); al += N[f].sum(); N[f] = 0; N[s*a1+(n-s)*a0 <= -Bajo] = 0; P = N
        o[nom] = dict(avisa=al, auditorias=au, tasa=au/T)
    return o
for th in (.0041, .0035):
    for b in (1., 1.5, 2.): pon(q='auditoria variable, 1%->2%', theta=th, B=b, **secuencial(.01, .02, th, b))
# 3. auditoria: diseños y suelos
for D, m, n1, k1, n2, k2 in ((2000, 3, 306, 5, 1079, 24), (5000, 14, 282, 5, 1027, 21), (10000, 36, 253, 4, 849, 18), (20000, 82, 231, 4, 954, 18)):
    t, r, p, N = .0035, .01, .03, 100000; ab = -math.log(.95)*D/N; g = (1+n2*t*binom.sf(k1-2, n1-1, t))/m; su = .95*kl(ab, .9)/kl(t, p)/D
    pon(q='dos ritmos', D=D, retraso=(n1+1)*m-1+n2, falsas=math.ceil(N/m)*r*binom.sf(k1-2, n1-1, r)*binom.sf(k2-1, n2, r), detecta=binom.sf(k1-1, n1, p)*binom.sf(k2-1, n2, p), gasto=g, suelo=su, razon=g/su, detecta_2=binom.sf(k1-1, n1, .02)*binom.sf(k2-1, n2, .02))
f = lambda D: kl(.9, -math.log(.95)*D/1e5)/(D*kl(.03, .01)); pon(q='D mínimo con 5 % fijo', D=brentq(lambda D: f(D)-.05, 1000, 50000))
# 4. limite: casos para que el margen de fallos sea 1,5 alfa
for a in (.01, .02): pon(q='casos 1,5 alfa', a=a, exacto=math.log(40)/kl(1.5*a, a), formula=8*math.log(40)/a)
