"""Recorre el piloto completo por línea de órdenes con un cliente inventado y comprueba los casos de mal uso. Deja la carpeta ejemplo_simulado/."""
import sys, os, csv, json, random, subprocess, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'ejemplo_simulado'); PY = [sys.executable, '-I', os.path.join(R, 'revision.py')]; rng = random.Random(77)
if os.path.exists(D): shutil.rmtree(D)
def run(*a, falla=None):
    p = subprocess.run(PY + [str(x) for x in a], capture_output=True, text=True); o = p.stdout + p.stderr
    assert (p.returncode != 0) == bool(falla) and (not falla or falla in o), (a, p.returncode, o); print('$', *a[:1], *a[2:], '->', 'RECHAZADO: ' + o.strip() if falla else o.strip()); return o
def esc(p, campos, filas):
    with open(os.path.join(D, p), 'w', encoding='utf-8-sig', newline='') as f: w = csv.DictWriter(f, campos, delimiter=';', restval=''); w.writeheader(); w.writerows(filas)
def lee(p): return list(csv.DictReader(open(os.path.join(D, p), encoding='utf-8-sig', newline=''), delimiter=';'))
run('iniciar', D); j = json.load(open(os.path.join(D, 'config.json'), encoding='utf-8')); j.update(cliente='EJEMPLO SIMULADO, no es un cliente', sistema='sistema inventado'); json.dump(j, open(os.path.join(D, 'config.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
esc('consecuencias.csv', ['tipo', 'que_pasa_si_falla', 'quien_lo_sufre', 'se_puede_deshacer', 'cuanto_se_tarda_en_notar', 'coste', 'grave', 'siempre_persona', 'quien_lo_decidio'],
    [dict(zip(['tipo', 'que_pasa_si_falla', 'coste', 'grave', 'siempre_persona'], x)) for x in [('baja', 'se corta el servicio a quien no lo pidió', '20', 'si', 'si'), ('devolucion', 'se paga de más', '3', 'si', 'no'), ('consulta', 'respuesta inútil', '1', 'no', 'no'), ('direccion', 'el paquete llega tarde', '2,5', 'no', 'no')]])
V = {}; OP = ['aceptar', 'rechazar', 'pedir datos']
def caso(i, forzar=False):
    t = rng.choices(['baja', 'devolucion', 'consulta', 'direccion'], [3, 20, 50, 27])[0]; c = 1 - min(.6, rng.betavariate(.5, 14)); d = rng.choice(OP); mal = forzar or rng.random() < (1 - c) * (.3 if t == 'devolucion' else 1); v = rng.choice([x for x in OP if x != d]) if mal else d; V[i] = v
    return dict(id=i, tipo=t, decision=d, confianza=f'{c:.4f}'.replace('.', ','), verdad=v)
esc('controles.csv', ['id', 'tipo', 'decision', 'confianza', 'verdad', 'de_donde_sale'], [caso(f'C{rng.randrange(10**6):06d}', True) for _ in range(60)])
run('preparar', D, 1, falla='No se encuentra') 
for t in range(1, 11):
    esc(f'lotes/lote_{t:02d}.csv', ['id', 'tipo', 'decision', 'confianza'], [{k: v for k, v in caso(f'C{t:02d}{i:04d}').items() if k != 'verdad'} for i in range(400)])
    if t == 6: run('preparar', D, 6, falla='aprender'); run('certificar', D, 1); run('aprender', D); run('aprender', D, falla='congelada')
    run('preparar', D, t)
    if t == 2: run('preparar', D, 2, falla='sorteada')
    q = f'colas/cola_{t:02d}.csv'; C = lee(q); assert not {'motivo', 'confianza', 'decision', 'tipo'} & set(C[0])
    if t == 1: run('cerrar', D, 1, falla='Falta la respuesta')
    for f in C: v = V[f['caso']]; f['respuesta_persona'] = v if rng.random() > .04 else rng.choice(OP + ['NS']); f['minutos'] = '1,5'; f['revisor'] = 'R1'
    esc(q, list(C[0]), C); run('cerrar', D, t); p = f'colas/arbitraje_{t:02d}.csv'
    if os.path.exists(os.path.join(D, p)):
        X = lee(p)
        for f in X: f['respuesta_arbitro'] = V[f['caso']]; f['arbitro'] = 'R2'
        esc(p, list(X[0]), X); run('cerrar', D, t)
    if t == 7: run('certificar', D, 2, falla='SIN CERTIFICADO')
run('certificar', D, 2); run('certificar', D, 2, falla='no se recalcula'); cj = os.path.join(D, 'config.json'); s = open(cj, encoding='utf-8').read(); open(cj, 'w', encoding='utf-8').write(s.replace('0.02', '0.05')); run('certificar', D, 2, falla='no son los que se usaron'); open(cj, 'w', encoding='utf-8').write(s)
# comprobación contra la verdad, que el programa no conoce
F = [f for t in range(6, 11) for f in lee(f'privado/resultado_{t:02d}.csv') if f['motivo'] != 'control']; vis = {f['id']: f for f in F}; j = [f for t in range(6, 11) for f in lee(f'lotes/lote_{t:02d}.csv')]
q = [f for f in j if (f['id'] not in vis or vis[f['id']]['motivo'] == 'azar') and (vis[f['id']]['respuesta_final'] if f['id'] in vis else f['decision']) != V[f['id']]]; print('VERDAD (solo se sabe por ser simulado): quedan', len(q), 'errores,', sum(f['tipo'] in ('baja', 'devolucion') for f in q), 'graves')
a = os.path.join(D, 'privado/resultado_07.csv'); s = open(a, 'rb').read(); open(a, 'ab').write(b'x'); os.rename(os.path.join(D, 'certificados/certificado_semana_2.md'), os.path.join(D, 'c.md')); run('certificar', D, 2, falla='ha cambiado'); open(a, 'wb').write(s); os.rename(os.path.join(D, 'c.md'), os.path.join(D, 'certificados/certificado_semana_2.md'))
b = os.path.join(D, 'registro.jsonl'); s = open(b, encoding='utf-8').read(); open(b, 'w', encoding='utf-8').write(s.replace('"casos": 400', '"casos": 401', 1)); run('certificar', D, 1, falla='alterado'); open(b, 'w', encoding='utf-8').write(s)
