import json; from auditoria import *
out = open('sensibilidad.jsonl', 'w')
for m, n1, k1, n2, k2 in ((14, 282, 5, 1027, 21), (36, 253, 4, 849, 18), (82, 231, 4, 954, 18)):
    d = dict(m=m, n1=n1, cota_auditorias_por_caso={t: (1 + n2 * t * binom.sf(k1 - 2, n1 - 1, t)) / m for t in (.002, .0035, .005, .0075, .01)}, potencia={x: binom.sf(k1 - 1, n1, x) * binom.sf(k2 - 1, n2, x) for x in (.015, .02, .025, .03, .04)},
             falsa_alarma_r=1e5 / m * .01 * binom.sf(k1 - 2, n1 - 1, .01) * binom.sf(k2 - 1, n2, .01), D=(n1 + 1) * m - 1 + n2)
    s = json.dumps(d, default=float); print(s); out.write(s + '\n')
D = 5000; ab = -math.log(.95) * D / 1e5; print('a media', ab, 'suelo fijo', suelo(.0035, .03, .01, D, .1, ab), 'min D con 5% fijo', next(D for D in range(500, 50000, 50) if suelo(.0035, .03, .01, D, .1, -math.log(.95) * D / 1e5)[1] <= .05))
