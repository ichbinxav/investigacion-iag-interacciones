"""Repite cada analisis publicado sobre los resultados guardados, en CPU y dentro de una jaula sin red ni escritura fuera de esta carpeta.
uso: python -I repite.py [nombre ...]      (sin nombres: todos)
Copia el programa original a trabajo/<prueba>/, cambia SOLO las rutas indicadas en 'subs', enlaza las entradas (solo lectura) y compara con lo publicado."""
import sys, os, json, re, time, shutil, subprocess, hashlib, math
from pathlib import Path
M = Path(__file__).resolve().parent; R = M.parent.parent; W = M / 'trabajo'; SAL = M / ('salidas_rescate' if '--rescate' in sys.argv else 'salidas')
S = Path('/private/tmp/claude-501/s/042050857586/scratchpad'); PY = '/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python'
CAMP = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a'); TOK = CAMP / 'work/mac_campaign/model/tokenizer.json'
JAULA = f'(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "{M}") (literal "/dev/null") (literal "/dev/dtracehelper"))'
if '--rescate' in sys.argv: JAULA += f'(deny file-read* (subpath "{S}"))'   # prueba de que no hace falta la carpeta temporal
TOPE = 118
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
P = lambda n: f'{S}/{n}'   # rutas originales (para sustituirlas)
RESC = '--rescate' in sys.argv   # usa las copias de rescate/ en vez de la carpeta temporal
Q = lambda n: str(M / 'rescate' / n) if RESC or not (S / n).exists() else P(n)   # datos y programas que solo estaban en la carpeta temporal
def carpeta(n): return [str(p.name) for p in sorted((R / n).iterdir()) if p.is_file()]
pol = [f.name for f in (R / 'politicas_contexto/resultados').glob('*.jsonl') if not f.name.startswith('resumen')]
# prog: (carpeta original, programa) | subs: rutas cambiadas | links: destino->origen | args | pub: salida impresa publicada | jsons: archivo generado -> publicado
J = {
 'combinado': dict(d='combinado_05B', prog='combinado_05B/analisis.py', links=['resultados.npz', 'resumen.json'], pub='combinado_05B/analisis.txt', jsons={'analisis.json': 'combinado_05B/analisis.json'}),
 'compensacion': dict(d='compensacion_05B', prog='compensacion_05B/analiza.py', subs=[(P('compensacion'), '@W')], links=['resultados'], pub='compensacion_05B/analisis.txt', jsons={'analisis.json': 'compensacion_05B/analisis.json'}),
 'compensacion_posterior': dict(d='compensacion_05B', prog='compensacion_05B/posterior.py', subs=[(P('compensacion/'), '@W/')], links=['resultados'], jsons={'posterior.json': 'compensacion_05B/posterior.json'}),
 'nuevos_1': dict(d='compensacion_05B/textos_nuevos', prog='compensacion_05B/textos_nuevos/analiza_nuevos.py', links=['textos.json', 'wiki', 'tres'], pub='compensacion_05B/textos_nuevos/analisis.txt', jsons={'analisis.json': 'compensacion_05B/textos_nuevos/analisis.json'}),
 'nuevos_64': dict(d='compensacion_05B/textos_nuevos', prog='compensacion_05B/textos_nuevos/analiza64.py', links=['textos.json', 'wiki', 'tres'], jsons={'analisis64.json': None}),
 'nuevos_f': dict(d='compensacion_05B/textos_nuevos', prog='compensacion_05B/textos_nuevos/analiza_f.py', links=['textos.json', 'wiki', 'tres'], pub='compensacion_05B/textos_nuevos/analisis_f.txt', jsons={'analisis_f.json': 'compensacion_05B/textos_nuevos/analisis_f.json'}),
 'nuevos_r': dict(d='compensacion_05B/textos_nuevos', prog='compensacion_05B/textos_nuevos/analiza_r.py', links=['textos.json', 'wiki', 'tres'], pub='compensacion_05B/textos_nuevos/analisis_r.txt', jsons={'analisis_r.json': 'compensacion_05B/textos_nuevos/analisis_r.json'}),
 'exl3': dict(d='exl3_05B', prog='exl3_05B/analiza_x.py', links=['textos.json', 'resultados/sellado'], pub='exl3_05B/resultados/analisis.txt', jsons={'resultados/analisis.json': 'exl3_05B/resultados/analisis.json'}),
 'exl3_verifica': dict(d='exl3_05B', prog='exl3_05B/verifica_x.py', links=['textos.json', 'resultados'], pub='exl3_05B/resultados/verifica.txt'),
 'rondas_resumen': dict(d='rondas_05B', prog='rondas_05B/resumen.py', links=['mps', 'historia.json', 'brazos.json']),
 'rondas_posterior': dict(d='rondas_05B', prog='rondas_05B/posterior.py', links=['examen.json', 'mediciones.jsonl', 'historia.json', 'controles.json']),
 'vectores_examen': dict(d='vectores_05B', prog='vectores_05B/analiza2.py', links=['out/' + p.name for p in sorted((R / 'vectores_05B/out').glob('ppl_dev_152_512_*.json'))], args=['512'], jsons={'out/examen.json': 'vectores_05B/out/examen.json'}),
 'vectores_fase1': dict(d='vectores_05B', prog='vectores_05B/resumen1.py', links=['out/fase1.jsonl']),
 'vectores_diag': dict(d='vectores_05B', prog='vectores_05B/ver_diag.py', links=['out/' + p.name for p in sorted((R / 'vectores_05B/out').glob('diag_*json'))]),
 'wl27': dict(d='wl27_prueba', prog='wl27_prueba/analisis.py', links=['resultados_nuevos.npz', 'nuevos.json'], pub='wl27_prueba/analisis_nuevos.txt', jsons={'resumen_nuevos.json': 'wl27_prueba/resumen_nuevos.json'}),
 'wl28_examen': dict(d='wl28_salida', prog='wl28_salida/analisis3.py', links=['resultados3.npz', 'mix_330.bin', 'mix_337.bin', 'seleccion3.npz'], args=['resultados3.npz', 'mix_337', str(TOK)], pub='wl28_salida/veredicto3.txt', jsons={'resultados3.json': 'wl28_salida/resultados3.json'}),
 'wl28_desarrollo1': dict(d='wl28_salida', prog='wl28_salida/ver.py', subs=[('wl28_salida/desarrollo.npz', 'desarrollo.npz')], links=['desarrollo.npz'], pub='wl28_salida/desarrollo.txt'),
 'wl28_desarrollo2': dict(d='wl28_salida', prog='wl28_salida/ver2.py', links=['desarrollo2.npz'], args=['desarrollo2.npz'], pub='wl28_salida/desarrollo2.txt'),
 'wl28_desarrollo3': dict(d='wl28_salida', prog='wl28_salida/ver2.py', links=['desarrollo3.npz'], args=['desarrollo3.npz'], pub='wl28_salida/desarrollo3.txt'),
 'votos': dict(d='votos_cifar10h', prog='votos_cifar10h/votos.py', args=[Q('cifar10h/votos.npz')], pub='votos_cifar10h/registro.log', jsons={'resultados.json': 'votos_cifar10h/resultados.json'}),
 'votos_rondas': dict(d='votos_cifar10h', prog='votos_cifar10h/posterior.py', links=['votos.py'], args=[Q('cifar10h/votos.npz'), 'rondas'], pub='votos_cifar10h/post_rondas.log'),
 'votos_eligiendo': dict(d='votos_cifar10h', prog='votos_cifar10h/posterior.py', links=['votos.py'], args=[Q('cifar10h/votos.npz'), 'eligiendo'], pub='votos_cifar10h/post_eligiendo.log'),
 'votos_unoauno': dict(d='votos_cifar10h', prog='votos_cifar10h/posterior.py', links=['votos.py'], args=[Q('cifar10h/votos.npz'), 'unoauno'], pub='votos_cifar10h/post_unoauno.log'),
 'votos_tandas': dict(d='votos_cifar10h', prog='votos_cifar10h/posterior.py', links=['votos.py'], args=[Q('cifar10h/votos.npz'), 'tandas'], pub='votos_cifar10h/post_tandas.log'),
 'votos_dificiles': dict(d='votos_cifar10h', prog='votos_cifar10h/dificiles.py', links=['votos.py'], args=[Q('cifar10h/votos.npz')], pub='votos_cifar10h/dificiles.log'),
 'ideas_sintetico': dict(d='tres_ideas', prog='tres_ideas/sintetico.py'),
 'ideas_refuta': dict(d='tres_ideas', prog='tres_ideas/refute_abcd.py'),
 'ideas_codigos': dict(d='tres_ideas', prog='tres_ideas/bf_EI.py'),
 'cuatro_bits_bytes': dict(d='campana_4bits', prog='campana_4bits/work/analizar.py', links=['dev', 'test'], args=['@W', Q('sensibilidad/shapes.json')], dirs=['work'], jsons={'work/nuevas.json': 'campana_4bits/work/nuevas.json'}),
 'cuatro_bits_curva': dict(d='campana_4bits', prog='campana_4bits/work/curva.py', subs=[(P('cuatro_bits'), '@W')], links=['dev', 'test', 'work']),
 'cuatro_bits_curva_sin435': dict(d='campana_4bits', prog='campana_4bits/work/curva.py', subs=[(P('cuatro_bits'), '@W')], links=['test', 'work'] + ['dev/' + p.name for p in sorted((R / 'campana_4bits/dev').iterdir()) if p.name != 'b4.35-m31']),
 'cuatro_bits_potencia': dict(d='campana_4bits', prog='campana_4bits/work/potencia.py', subs=[(P('cuatro_bits'), '@W')], links=['dev', 'test']),
 'estandar': dict(d='codec_contra_estandar', prog='codec_contra_estandar/analiza.py', args=[Q('decisivo'), '23', 'analisis.json'], jsons={'analisis.json': 'codec_contra_estandar/artefactos/analisis.json'}),
 'estandar_tablas': dict(d='codec_contra_estandar', prog='codec_contra_estandar/tablas.py', args=[str(R / 'codec_contra_estandar/artefactos/analisis.json'), 'tablas.md'], textos={'tablas.md': 'codec_contra_estandar/artefactos/tablas.md'}),
 'vocab_rejilla': dict(d='resultados_vocabulario_05B', prog=Q('cabeza/analiza.py'), subs=[(P('cabeza'), '@W')], links=[('out/grid_dev.json', 'resultados_vocabulario_05B/grid_dev.json'), ('out/grid_test.json', 'resultados_vocabulario_05B/grid_test.json')], args=['grid_dev.json', 'grid_test.json'], pub='resultados_vocabulario_05B/analisis_grid.md'),
 'vocab_proteccion': dict(d='resultados_vocabulario_05B', prog=Q('cabeza/analiza.py'), subs=[(P('cabeza'), '@W')], links=[('out/prot_dev.json', 'resultados_vocabulario_05B/prot_dev.json'), ('out/prot_test.json', 'resultados_vocabulario_05B/prot_test.json')], args=['prot_dev.json', 'prot_test.json'], pub='resultados_vocabulario_05B/analisis_prot.md'),
 'vocab_curva': dict(d='resultados_vocabulario_05B', prog=Q('cabeza/curva.py'), subs=[(P('cabeza'), '@W')], links=[(f'out/{x}.json', f'resultados_vocabulario_05B/{x}.json') for x in ('grid_dev', 'grid_test', 'prot_dev', 'prot_test')], binarios={'out/curva.png': 'resultados_vocabulario_05B/curva.png'}),
}
SP = [(P('politicas'), '@W')]
for nom, prog, args, js in (('politicas_350', 'analisis.py', ['350'], {'resultados/resumen.jsonl': 'politicas_contexto/resultados/resumen.jsonl'}), ('politicas_300', 'analisis.py', ['300'], {'resultados/resumen.jsonl': 'politicas_contexto/resultados/resumen_N300.jsonl'}),
        ('politicas_cruce', 'cruce.py', ['350'], {'resultados/cruce.json': 'politicas_contexto/resultados/cruce.json'}), ('politicas_cobertura', 'cobertura.py', [], {}), ('politicas_rescore', 'rescore.py', [], {}), ('politicas_perdidasE', 'perdidas_E.py', [], {}), ('politicas_contdiff', 'contdiff.py', [], {}), ('politicas_verif2', 'verif2.py', [], {}), ('politicas_planes', 'dedupe.py', [], {})):
    J[nom] = dict(d='politicas_contexto', prog='politicas_contexto/' + prog, subs=SP, extra=['politicas_contexto/common.py'], links=['resultados/' + p for p in pol], args=args, jsons=js)
J['politicas_verif'] = dict(d='politicas_contexto', prog='politicas_contexto/verif.py', subs=SP, extra=['politicas_contexto/common.py'], links=[('probe', Q('politicas/probe'))])
J['politicas_lote'] = dict(d='politicas_contexto', prog='politicas_contexto/cmpbatch.py', subs=SP, extra=['politicas_contexto/common.py'], links=[(x, Q('politicas/' + x)) for x in ('bt2', 'bt8', 'bt16')])

NUM = re.compile(r'[-+]?\d[\d_]*(?:[.,]\d+)*(?:[eE][-+]?\d+)?')
def difs_json(a, b, r='', out=None):
    out = [] if out is None else out
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, (str, type(None))) or isinstance(b, (str, type(None))):
        if a != b: out.append((r, a, b))
    elif isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: out.append((r + '/' + k, 'falta' if k not in a else 'sobra', ''))
            else: difs_json(a[k], b[k], r + '/' + k, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append((r, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)): difs_json(x, y, f'{r}/{i}', out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not (a == b or (a != a and b != b) or math.isclose(a, b, rel_tol=1e-9, abs_tol=0.0)): out.append((r, a, b))
    else: out.append((r, str(a)[:60], str(b)[:60]))
    return out
def lee_json(p):
    t = Path(p).read_text()
    return [json.loads(l) for l in t.splitlines() if l.strip()] if str(p).endswith('l') else json.loads(t)
def compara_texto(a, b):
    """a: repetido, b: publicado"""
    if a == b: return 'IDENTICO', []
    if a.split() == b.split(): return 'IGUAL EN NUMEROS', ['solo cambian espacios o saltos de linea']
    A, B = a.splitlines(), b.splitlines(); d = [(i + 1, x[:260], y[:260]) for i, (x, y) in enumerate(zip(A, B)) if x != y]
    if len(A) != len(B): d.append(('lineas', len(A), len(B)))
    return ('IGUAL EN NUMEROS' if NUM.findall(a) == NUM.findall(b) else 'DIFIERE'), d
def compara_json(p, q):
    if Path(p).read_bytes() == Path(q).read_bytes(): return 'IDENTICO', []
    d = difs_json(lee_json(p), lee_json(q)); return ('DIFIERE' if d else 'IGUAL EN NUMEROS'), d

def corre(nom):
    j = J[nom]; w = W / nom; shutil.rmtree(w, ignore_errors=True); w.mkdir(parents=True)
    def fuente(p): return Path(p) if str(p).startswith('/') else R / p
    for p in [j['prog']] + j.get('extra', []):
        t = fuente(p).read_text(); usadas = []
        for a, b in j.get('subs', []):
            if a in t: usadas.append((a, t.count(a))); t = t.replace(a, b.replace('@W', str(w)))
        (w / fuente(p).name).write_text(t)
    for d in j.get('dirs', []): (w / d).mkdir()
    for l in j.get('links', []):
        a, b = l if isinstance(l, tuple) else (l, f"{j['d']}/{l}"); (w / a).parent.mkdir(parents=True, exist_ok=True); assert fuente(b).exists(), b; (w / a).symlink_to(fuente(b))
    env = dict(PATH='/usr/bin:/bin', HOME=str(w), OMP_NUM_THREADS='2', VECLIB_MAXIMUM_THREADS='2', MPLCONFIGDIR=str(w / '.mpl'), TMPDIR=str(w), PYTHONDONTWRITEBYTECODE='1', LANG='en_US.UTF-8')
    cmd = ['/usr/bin/sandbox-exec', '-p', JAULA, PY, '-I', '-B', Path(j['prog']).name] + [a.replace('@W', str(w)) for a in j.get('args', [])]; t0 = time.time()
    try: r = subprocess.run(cmd, cwd=w, env=env, capture_output=True, text=True, timeout=TOPE); rc, so, se = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e: rc, so, se = 'TIEMPO', (e.stdout or b'').decode(), (e.stderr or b'').decode()
    (SAL / f'{nom}.txt').write_text(so); shutil.rmtree(w / '.mpl', ignore_errors=True)
    x = dict(prueba=nom, programa=str(j['prog']).replace(str(S), 'SCRATCH').replace(str(M), 'M'), sha_programa=sha(fuente(j['prog']))[:16], rutas_cambiadas=usadas, args=[a.replace(str(S), 'SCRATCH').replace(str(M), 'M') for a in j.get('args', [])], codigo=rc, segundos=round(time.time() - t0, 1), error=se[-600:], comparaciones=[])
    if rc == 0 or rc == 'TIEMPO':
        if j.get('pub'): n, d = compara_texto(so, (R / j['pub']).read_text()); x['comparaciones'].append(dict(que='salida impresa', publicado=j['pub'], nivel=n if rc == 0 else 'INCOMPLETO: ' + ('coincide hasta donde llega' if (R / j['pub']).read_text().startswith(so) else 'DIFIERE'), diferencias=d[:60], n_dif=len(d)))
        for g, p in j.get('jsons', {}).items():
            if not (w / g).exists(): x['comparaciones'].append(dict(que=g, publicado=p, nivel='NO GENERADO')); continue
            shutil.copy(w / g, SAL / f'{nom}__{Path(g).name}')
            if p is None: x['comparaciones'].append(dict(que=g, publicado=None, nivel='SIN PUBLICADO')); continue
            n, d = compara_json(w / g, R / p); x['comparaciones'].append(dict(que=g, publicado=p, nivel=n, diferencias=d[:60], n_dif=len(d)))
        for g, p in j.get('textos', {}).items(): n, d = compara_texto((w / g).read_text(), (R / p).read_text()); x['comparaciones'].append(dict(que=g, publicado=p, nivel=n, diferencias=d[:60], n_dif=len(d)))
        for g, p in j.get('binarios', {}).items(): x['comparaciones'].append(dict(que=g, publicado=p, nivel='IDENTICO' if sha(w / g) == sha(R / p) else 'DIFIERE'))
        if not x['comparaciones']: x['comparaciones'].append(dict(que='salida impresa', publicado=None, nivel='SIN PUBLICADO'))
    shutil.rmtree(w, ignore_errors=True)
    (SAL / 'estado').mkdir(exist_ok=True); json.dump(x, open(SAL / 'estado' / f'{nom}.json', 'w'), indent=1, ensure_ascii=False)
    print(f"{nom:24s} rc={rc} {x['segundos']:6.1f}s", *[f"[{c['que']}: {c['nivel']}{' ' + str(c.get('n_dif')) if c.get('n_dif') else ''}]" for c in x['comparaciones']], (se[-300:] if rc not in (0,) else ''), flush=True)
if __name__ == '__main__':
    SAL.mkdir(exist_ok=True); W.mkdir(exist_ok=True)
    for n in ([a for a in sys.argv[1:] if not a.startswith('--')] or J): corre(n)
