"""Resumen de tandas: tareas resueltas, alarmas y prediccion, por familia. Uso: resume.py CARPETA etiqueta_gen ..."""
import json, sys, glob, collections as c
D = sys.argv[1]; T = {}
for e in sys.argv[2:]:
    g = c.defaultdict(lambda: [0] * 9)
    for p in glob.glob(f'{D}/{e}_[0-9].jsonl'):
        for l in open(p):
            for f in json.loads(l)['mundos']:
                for k in (f['tipo'], 'AJENOS' if f['ajena'] else 'CATALOGO', 'TODO'):
                    z = g[k]; z[0] += 1
                    if 'error' in f: z[8] += 1; print(f['error'][-300:]) if z[8] < 2 else 0; continue
                    al = [a for a, x in f['informe'].items() if x == 'ajena']; z[1] += bool(al); z[2] += sum(t[1] for t in f['tareas']); z[3] += len(f['tareas']); z[4] += f['pred_bien']; z[5] += f['pred_tot']; z[6] += f['pred_ajena'][0]; z[7] += f['pred_ajena'][2]
                    if k == 'TODO': T.setdefault(e, []).append(f['cpu'])
    V = sorted(json.loads(l)['vida'] for p in glob.glob(f'{D}/{e}_[0-9].jsonl') for l in open(p)); print('' if V == list(range(V[0], V[0] + len(V))) else f'  !!! FALTAN VIDAS: hay {V}', end='')
    print('==', e, len(V), 'vidas', 'cpu media %.2f max %.1f' % (sum(T[e]) / len(T[e]), max(T[e])))
    for k, z in sorted(g.items(), key=lambda x: x[0]): print(f"  {k:12s} n={z[0]:4d} alarma {100*z[1]/z[0]:5.1f}  tareas {100*z[2]/max(1,z[3]):5.1f}  pred {100*z[4]/max(1,z[5]):5.1f}  pred_ajena {100*z[6]/max(1,z[7]):5.1f}" + (f'  ERRORES {z[8]}' if z[8] else ''))
