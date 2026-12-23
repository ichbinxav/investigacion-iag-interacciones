"""a) interaccion sin sesgo de eleccion (sencillo se eligio con OTRAS 24 ventanas) y cota por el tope 4; b) que deriva decidio la ronda 3."""
from base import *
p = P.partida; b = nll('calibracion', p); d = {k: nll('calibracion', P.mueve(p, {k: c})) - b for k, c in CAMB.items()}; T = nll('calibracion', SENC) - b
raros = [k for k, c in CAMB.items() if P.id(P.mueve(p, {k: c}, tope=4)) != P.id(P.mueve(p, {k: c}))]; print('efecto de los 5 grupos con tope', {k: round(d[k].mean(), 4) for k in raros})
print('teselas que cambian el 5 por 4: % de pesos del grupo', {k: round(100 * (P.media(P.mueve(p, {k: 1}), k) - P.media(P.mueve(p, {k: 1}, tope=4), k)), 1) for k in raros})
S17 = sum(v for k, v in d.items() if k not in raros); print('cota: suma de los otros 17 (los 5 con tope cuentan 0)', round(S17.mean(), 4), 'real', round(T.mean(), 4), 'dif', [round(x, 4) for x in ic(T - S17)])
for h in H[2:3]:
    for y in h['deriva']:
        if (y['grupo'], y['paso']) in (('L00.attn', -1), ('L12.attn', 1), ('L12.attn', -1)): print('ronda 3', {k: (round(v, 5) if isinstance(v, float) else v) for k, v in y.items()})
q = P.mueve(SENC, elegido(H[0])['cambios'])
for k, c in (('L00.attn', -1), ('L12.attn', 1)): a, z = (nll('calibracion', P.mueve(x, {k: c})) - nll('calibracion', x) for x in (SENC, q)); print(k, c, 'desde sencillo', round(a.mean(), 5), 'tras ronda 1', round(z.mean(), 5), 'cambio', [round(t, 5) for t in ic(z - a)])
print('particion validacion: comparaciones contra la referencia hechas', sum(1 for h in H if elegido(h)['cambios']), ' p unilateral ronda 5:', end=' ')
a, z = (P.mueve(SENC, {}),) * 2; s = SENC; L = []
for h in H:
    if h['aceptada']: n = P.mueve(s, elegido(h)['cambios']); x = nll('validacion', n) - nll('validacion', s); L.append((h['ronda'], round(float(x.mean() / (x.std(ddof=1) / 16)), 2))); s = n
print('z por ronda aceptada', L)
