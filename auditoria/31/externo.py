"""El factor 0,732 (ajustado en los 3 controles) examinado fuera: intercambios_05B, 12 conjuntos, 24 ventanas de dev, misma partida."""
from base import *
z = [json.loads(l) for l in open(INT / 'resultados.jsonl')]; z = [x for x in z if x['tipo'] == 'conjunto']
s, r = (np.array([x[k] for x in z]) for k in ('suma', 'real')); print('suma', s.round(4), '\nreal', r.round(4), '\ncociente', (r / s).round(3))
print('error abs medio: suma', round(np.abs(s - r).mean(), 4), ' suma x 0.732', round(np.abs(.732 * s - r).mean(), 4), '| distancia entre conjuntos (cambios distintos del primero)', [len(set(x['cambios'].items()) ^ set(z[0]['cambios'].items())) for x in z])
p = P.partida; b = nll('calibracion', p); ch = {k: d for k, d in CAMB.items()}; d = {k: nll('calibracion', q) - b for k, c in ch.items() if ('calibracion', P.id(q := P.mueve(p, {k: c}))) in DB}
S = sum(d.values()); T = nll('calibracion', SENC) - b; i = ic(T - S); print('sencillo en las 64 ventanas: grupos medidos', len(d), 'de', len(ch), 'suma', round(S.mean(), 4), 'real', round(T.mean(), 4), 'cociente', round(T.mean() / S.mean(), 3), 'diferencia', [round(x, 4) for x in i])
print('OJO: con tope 4 en sencillo (algunas teselas no suben a 5); grupos afectados:', [k for k, c in ch.items() if P.id(P.mueve(p, {k: c}, tope=4)) != P.id(P.mueve(p, {k: c}))])
print('error abs medio de no predecir nada (real=0) en los conjuntos de rondas 2-7:', round(np.mean([abs(c['real']) for h in H[1:] for c in h['candidatos'] if c['cambios']]), 5))
n1 = 75 * 24; n2 = 94 * 64; n3 = 188 * 64; print('ventanas evaluadas: sencillo + ronda 1', n1 + n2, ' control', n3, ' proporcion', round((n1 + n2) / n3, 3))
