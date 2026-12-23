"""Auditoria 35. Solo lee datos guardados; no carga el modelo."""
import json, pickle, re, sys, numpy as np
from pathlib import Path
from collections import Counter
R = Path(__file__).resolve().parents[2]; C = R/'combinado_05B'; I = R/'intercambios_05B'
z = np.load(C/'resultados.npz'); an = json.load(open(C/'analisis.json')); res = json.load(open(C/'resumen.json'))
P = {f: [x for l in ('en','es','zh') for x in pickle.load(open(C/f'{f}.{l}.pkl','rb'))] for f in ('examen','calib','noticias')}
def ic(d, g, estr, n=20000):
    """bootstrap por grupos g dentro de cada estrato, media por documento, mismo peso por estrato"""
    r = np.random.default_rng(7); m = 0; s = 0; L = np.unique(estr)
    for l in L:
        k = estr == l; x = d[k]; _, h = np.unique(g[k], return_inverse=True); G = h.max()+1
        a = np.bincount(h, x, G); b = np.bincount(h, minlength=G); m += x.mean()/len(L)
        j = r.integers(0, G, (n, G)); s = s + a[j].sum(1)/b[j].sum(1)/len(L)
    return [round(float(100*(np.exp(q)-1)), 2) for q in (m, *np.quantile(s, [.025,.975]))]
print('== combinado: cifras publicadas recalculadas (bootstrap propio)')
for f in ('examen','noticias'):
    L = z[f+'.idioma']; p = {a: z[f'{f}.nll.{a}'].astype('d').mean(1) for a in res['bytes']}
    assert list(L) == [x['idioma'] for x in P[f]]
    sh = [set(zip(*[x['ids'][k:] for k in range(8)])) for x in P[f]]
    par = list(range(len(sh)))
    def raiz(i):
        while par[i] != i: i = par[i]
        return i
    n = 0
    for i in range(len(sh)):
        for j in range(i):
            if L[i] == L[j]:
                c = len(sh[i] & sh[j])/min(len(sh[i]), len(sh[j]))
                if c > .1: n += 1; par[raiz(i)] = raiz(j)
    g = np.array([raiz(i) for i in range(len(sh))]); print(f, 'parejas de documentos con >10 % de 8-gramas comunes:', n, '; grupos', len(set(g)), 'de', len(g))
    for a, b in (('actual','uniforme'),('vocab','actual'),('capas','actual'),('ambos','actual'),('ambos','vocab'),('ambos','capas'),('ambos','awq')):
        d = p[a]-p[b]; print(f'  {a}-{b}: publicado', [round(v,2) for v in an[f][f'todos.{a}-{b}']], '| propio por documento', ic(d, np.arange(len(d)), L), '| por grupo de parecidos', ic(d, g, L), '| mejoran', int((d<0).sum()), 'de', len(d))
    d = p['ambos']-p['vocab']-p['capas']+p['actual']; print('  interaccion', [round(v,2) for v in an[f]['todos.interaccion']], ic(d, g, L))
print('== fuga calibracion -> examen')
cal = set(); [cal.update(zip(*[x['ids'][k:] for k in range(8)])) for x in P['calib']]
for f in ('examen','noticias'):
    fr = np.array([np.mean([t in cal for t in zip(*[x['ids'][k:] for k in range(8)])]) for x in P[f]]); print(f, '8-gramas ya vistos en calibracion: media', round(100*fr.mean(),2), '% ; documentos >10 %:', int((fr>.1).sum()), '; max', round(100*fr.max(),1))
    if f == 'examen':
        L = z['examen.idioma']; k = fr <= .1; d = z['examen.nll.vocab'].astype('d').mean(1)-z['examen.nll.actual'].astype('d').mean(1); print('   vocab-actual sin esos documentos', ic(d[k], np.flatnonzero(k), L[k]))
ids = lambda f: {(x['idioma'], x['pageid']) for x in P[f]}; print('paginas comunes examen/calib:', len(ids('examen') & ids('calib')))
w = json.load(open(R/'wl27_prueba/nuevos.json')); print('paginas comunes examen/WL27:', len({(x['idioma'],x['pageid']) for x in w if 'pageid' in x} & ids('examen')))
print('== vocabulario: filas')
V, G = 151936, 7; cc = {l: np.zeros(V) for l in ('en','es','zh')}
for x in P['calib']: np.add.at(cc[x['idioma']], x['ids'], 1)
fr = sum(c/c.sum() for c in cc.values()); o = np.argsort(-fr, kind='stable'); rg = np.empty(V,int); rg[o] = np.arange(V); assert (rg[np.array([x['ids'][1:] for x in P['examen']])] == z['examen.rango']).all()
b = np.full(V,2); b[o[:8192]] = 6; b[o[8192:40273]] = 4; b[o[40273:40273+res['filas']['tres']['3']]] = 3
print('filas vistas al calibrar', int((fr>0).sum()), '; no vistas con 3 bits', int(((fr==0)&(b==3)).sum()), '; no vistas con 2 bits', int(((fr==0)&(b==2)).sum()), '; vistas con 2 bits', int(((fr>0)&(b==2)).sum()))
print('== daño de vocab frente a actual segun bits de la fila objetivo (examen; nats/token y aportacion a la media)')
X = np.array([x['ids'] for x in P['examen']]); D = z['examen.nll.vocab'].astype('d')-z['examen.nll.actual'].astype('d'); L = z['examen.idioma']; bo = b[X[:,1:]]; vis = fr[X[:,1:]]>0
for l in ('en','es','zh'):
    k = L == l
    for q in (6,4,3,2):
        s = bo[k]==q
        if s.any(): print(f'  {l} {q} bits: {100*s.mean():5.2f}% casos, {D[k][s].mean():+.3f}, aporta {D[k][s].sum()/s.size:+.4f}; no vistas en calibracion {100*(~vis[k])[s].mean():.0f}%')
json.dump(b.tolist(), open(sys.argv[1]+'/bits.json','w')) if len(sys.argv)>1 else None
