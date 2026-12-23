"""1) cifras del examen desde mediciones_examen.jsonl; 2) bytes; 3) suma/real: interaccion o ruido; 4) una ronda a igual gasto de medidas."""
from base import *
print('--- examen, desde las perdidas guardadas'); X = {x['etiqueta']: x for x in map(json.loads, open(W / 'mediciones_examen.jsonl'))}
E = {k: np.array(v['nll']) for k, v in X.items()}; E['original'] = np.array(json.load(open(W / 'examen_original.json')))
for k, v in E.items(): print(k, round(math.exp(v.mean()), 4), 'igual que examen.json', np.array_equal(v, EX['nll'][k]))
for k, b in BR['brazos'].items(): p = arr(b['bits']); assert P.id(p) == b['id'] == X[k]['id'] and P.bytes(p) == b['bytes'] == X[k]['bytes']
print('huellas y bytes de los 6 repartos: cuadran')
for a in EX['pares']: x, y = a.split(' / '); z = [pct(q) for q in ic(E[x] - E[y])]; assert np.allclose(z, EX['pares'][a]['cambio_pct'], atol=1e-6)
print('12 intervalos: repiten'); print('dependencia: autocorrelacion lag1 de rondas-control', round(float(np.corrcoef((d := E['rondas'] - E['una_pasada_medida'])[:-1], d[1:])[0, 1]), 3))
for L in (32, 64):
    m = d.reshape(-1, L).mean(1); q = m[np.random.default_rng(7).integers(0, len(m), (20000, len(m)))].mean(1); print('tramos', L, [round(pct(z), 2) for z in np.quantile(q, [.025, .975])])

print('--- suma prevista y real en las MISMAS 64 ventanas (sin ruido de muestra entre ambas): la diferencia es interaccion')
p0 = P.partida; n0 = nll('calibracion', p0); v0 = nll('validacion', p0)
def linea(nom, p, ch, q, base, partes=None):
    s = sum(nll('calibracion', P.mueve(p, {k: d})) - base for k, d in ch.items()); r = nll('calibracion', q) - base; z = ic(s - r)
    print(nom, 'n', len(ch), 'suma', round(s.mean(), 4), 'real', round(r.mean(), 4), 'interaccion', [round(-x, 4) for x in (z[0], z[2], z[1])], 'ventanas con real>suma', int((r > s).sum()), '/ 64'); return s, r
for nom, c in C['planes'].items():
    if nom == 'una_pasada_extrapolada':
        print('  extrapolada con sus niveles MEDIDOS:', end=' ')
    q = P.mueve(p0, c['cambios']); s, r = linea(nom, p0, c['cambios'], q, n0); v = nll('validacion', q) - v0; print('   real en validacion', round(v.mean(), 4), ' proporcion validacion/calibracion', round(v.mean() / r.mean(), 3))
p = SENC; vb = nll('validacion', p)
for h in H:
    b = nll('calibracion', p); e = elegido(h); q = P.mueve(p, e['cambios'])
    for c in h['candidatos']:
        if len(c['cambios']) > 1: linea(f"ronda {h['ronda']} {c['regla']}", p, c['cambios'], P.mueve(p, c['cambios']), b)
    if h['aceptada']: vq = nll('validacion', q); print('   validacion', round((vq - vb).mean(), 4)); p = q; vb = vq
assert P.id(p) == json.load(open(W / 'final.json'))['id']

print('--- a igual gasto: sencillo + UNA ronda contra la mejor pasada unica, validacion (256)')
r1 = P.mueve(SENC, elegido(H[0])['cambios']); f = arr(json.load(open(W / 'final.json'))['bits'])
for nom, a, b in [('ronda1/control', r1, 'una_pasada_medida'), ('final/control', f, 'una_pasada_medida'), ('final/ronda1', f, r1), ('ronda1/sencillo', r1, SENC), ('una_ronda_nueva/sencillo', 'una_ronda_nueva', SENC)]:
    a, b = (P.mueve(p0, C['planes'][x]['cambios']) if isinstance(x, str) else x for x in (a, b)); d = nll('validacion', a) - nll('validacion', b); m = d.reshape(-1, 8).mean(1); q = m[np.random.default_rng(7).integers(0, 32, (20000, 32))].mean(1)
    print(nom, [round(pct(x), 2) for x in ic(d)], 'tramos de 8', [round(pct(x), 2) for x in np.quantile(q, [.025, .975])], 'mejor en', int((d < 0).sum()))
print('medidas de calibracion: ronda 1', sum(1 for x in DB.values() if x['particion'] == 'calibracion' and x['etiqueta'].startswith(('r1', 'r0'))), ' control medido', len(C['medidas']) + 2)
