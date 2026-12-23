"""Registros sintéticos. La verdad sale del mecanismo oculto, no de las reglas del detector."""
import random, math
from collections import OrderedDict
BASE = dict(calc=.3, lect=.3, guar=.2, voto=.2, pura=.7, oculto=.02, alias=.03, sello=.6, cambia=.2, util=.7, externo=.1, zipf=1.1, claves=400, retardo=.15)
TIPOS = {
 'sensores':  dict(calc=.1, lect=.8, guar=.1, voto=0., cambia=.15),
 'servicio':  dict(calc=.8, lect=.1, guar=.1, voto=0., zipf=1.3, pura=.9),
 'ia':        dict(calc=.7, lect=.1, guar=.1, voto=.1, pura=.3, zipf=.9, alias=.1),
 'almacen':   dict(calc=.1, lect=.1, guar=.8, voto=0., util=.4),
 'decisiones':dict(calc=.05, lect=.1, guar=.05, voto=.8),
 'limpio':    dict(voto=0., calc=.4, lect=.3, guar=.3, zipf=0., claves=20000, cambia=.98, util=.995, externo=0., alias=0.),
 'trampa':    dict(voto=0., calc=.4, lect=.4, guar=.2, pura=0., oculto=.0002, sello=0., cambia=.1, util=.5, externo=1., alias=0.)}

def genera(tipo, semilla, dias=28, por_dia=300, cache=200, cambio_en=None):
    r = random.Random(f'{tipo}-{semilla}'); P = {**BASE, **TIPOS[tipo]}
    for k in ('pura', 'sello', 'cambia', 'util', 'externo', 'alias'):          # cada registro es otro sistema
        if 0 < P[k] < .98: P[k] = min(.97, max(.01, P[k]*r.uniform(.7, 1.3)))
    nF, nK = 12, P['claves']; pura = [r.random() < P['pura'] for _ in range(nF)]; estado = [0]*nF
    costeF = [math.exp(r.gauss(0, .8)) for _ in range(nF)]
    ac, s = [], 0.
    for i in range(nK): s += (i+1)**-P['zipf']; ac.append(s)
    kk = range(nK); fuentes = 25; sello = [r.random() < P['sello'] for _ in range(fuentes)]
    val, ult = [0]*fuentes, [None]*fuentes; ritmo = [min(1, P['cambia']*r.uniform(.3, 1.7)) if P['cambia'] < .98 else .98 for _ in range(fuentes)]
    lru, eventos, verdad, ndec, i = OrderedDict(), [], {}, 0, 0
    def consumo(t):                                    # (hay uso, alguien fuera del registro)
        u = r.random() < P['util']; ext = (not u) and r.random() < P['externo']
        if u: eventos.append((t + r.expovariate(1/P['retardo']), 'uso', str(i)))
        return u or ext
    for d in range(dias):
        if d == cambio_en: P['calc'], P['lect'], P['guar'], P['voto'] = P['guar'], P['calc'], P['voto'], P['lect']; P['util'] = .97; ritmo = [.9]*fuentes
        peso = [P['calc']*math.exp(r.gauss(0, .3)), P['lect']*math.exp(r.gauss(0, .3)), P['guar']*math.exp(r.gauss(0, .3)), P['voto']/6*math.exp(r.gauss(0, .3))]
        n = int(por_dia*math.exp(r.gauss(0, .25)))
        for j, q in enumerate(r.choices((0, 1, 2, 3), weights=peso, k=n)):
            t = d + j/n; i += 1
            if q == 0:
                f = r.randrange(nF); x = r.choices(kk, cum_weights=ac)[0]
                if not pura[f] and r.random() < P['oculto']*12: estado[f] += 1
                ent = f'{x}b' if r.random() < P['alias'] else str(x)
                rep = (f, x) in lru; lru[(f, x)] = 1; lru.move_to_end((f, x))
                if len(lru) > cache: lru.popitem(last=False)
                c = costeF[f]*math.exp(r.gauss(0, .2)); usado = consumo(t)
                eventos.append((t, 'calculo', f'f{f}', ent, f'{f}.{x}.{estado[f]}', c, str(i)))
                verdad[str(i)] = int((pura[f] and rep) or not usado)
            elif q == 1:
                k = r.randrange(fuentes)
                if r.random() < ritmo[k]: val[k] += 1
                eventos.append((t, 'lectura', f's{k}', '', str(val[k]), 1., str(i)))
                verdad[str(i)] = int(sello[k] and ult[k] == val[k]); ult[k] = val[k]
            elif q == 2:
                usado = consumo(t); eventos.append((t, 'guardado', f'o{i}', '', '', r.choice((.5, 1., 4.)), str(i)))
                verdad[str(i)] = int(not usado)
            else:                                      # el sistema lee siempre los n votos
                nn = r.choice((5, 7, 9)); k = (nn+1)//2; ndec += 1; pp = r.betavariate(.6, .6); u = 0; vv = [int(r.random() < pp) for _ in range(nn)]
                for m, v in enumerate(vv):
                    i += 1; fijo = all((sum(vv[:m])+z >= k) == (sum(vv[:m]) >= k) for z in range(nn-m+1))   # verdad por enumeración
                    eventos.append((t + m*1e-7, 'voto', f'd{ndec}', f'{k}/{nn}', str(v), 1., str(i))); verdad[str(i)] = int(fijo)
    eventos.sort(key=lambda e: e[0])
    filas = [(f'u{n}', int(e[0]), 'uso', e[2], '', '', 0.) if e[1] == 'uso' else (e[6], int(e[0]), *e[1:6]) for n, e in enumerate(eventos)]
    return filas, verdad
