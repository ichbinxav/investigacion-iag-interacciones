"""uso: resume.py archivos.jsonl...  Tabla de estados y aciertos por tipo; agrupa por (n,eps) si se pide con --det"""
import sys,json,collections as C, numpy as np
det='--det' in sys.argv; D=[json.loads(l) for a in sys.argv[1:] if a!='--det' for l in open(a)]
M=['certificado','mdl_ampliado','residuo_permutado','mdl_completo','bondad_mdl','arbol','arbol_pasado','tabla_completa','solo_catalogo']
G=C.defaultdict(list)
for d in D: G[(d['tipo'],)+((d['n'],d['eps']) if det else ())].append(d)
for g,L in G.items():
    print('\n',*g,'mundos',len(L),'techo %.3f'%np.mean([d['techo'] for d in L]))
    for m in M:
        c=C.Counter(d['est'][m] for d in L); print('  %-14s ac %.3f'%(m,np.mean([d['acc'][m] for d in L])),dict(c))
