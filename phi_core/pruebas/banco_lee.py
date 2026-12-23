"""Compara dos carpetas del banco comun. Uso: banco_lee.py carpeta_base carpeta_candidato"""
import json, glob, sys, os, collections
def lee(d):
    R = {}
    for f in glob.glob(os.path.join(d, '*.json')):
        try: r = json.loads(open(f).read()); R[(r['n'], r['tipo'], r['k'])] = r
        except Exception: print('ROTO', f)
    return R
A, B = lee(sys.argv[1]), lee(sys.argv[2]); K = sorted(set(A) & set(B)); print('casos comunes', len(K), 'de', len(A), 'y', len(B), '| con error:', len(glob.glob(os.path.join(sys.argv[2], '*.err'))))
for n in (100, 300):
    print(f'--- {n} observaciones: tipo, acierto base -> candidato, gana/empata/pierde, seg base -> candidato, fiables, avisos')
    for t in sorted({k[1] for k in K}):
        q = [k for k in K if k[0] == n and k[1] == t]
        if not q: continue
        a = [A[k]['acierto'] for k in q]; b = [B[k]['acierto'] for k in q]; m = lambda v: sum(v) / len(v)
        print(f"{t:9s} {m(a):.3f} -> {m(b):.3f}  {sum(y > x + .005 for x, y in zip(a, b))}/{sum(abs(y - x) <= .005 for x, y in zip(a, b))}/{sum(y < x - .005 for x, y in zip(a, b))}  seg {m([A[k]['seg'] for k in q]):.1f} -> {m([B[k]['seg'] for k in q]):.1f}  fiables {sum(A[k]['estado'] == 'fiable' for k in q)} -> {sum(B[k]['estado'] == 'fiable' for k in q)}  avisos {sum(len(A[k]['avisos']) for k in q)} -> {sum(len(B[k]['avisos']) for k in q)}  lenguaje {collections.Counter(str(B[k]['lenguaje']) for k in q).most_common(2)}")
