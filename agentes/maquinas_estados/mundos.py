"""Generador RECONSTRUIDO (worlds.py e isolated.py no estan). Cinco familias con las propiedades que describe el traspaso."""
import random
from comun import minimiza,forma
TAM=[3]*40+[4]*44+[5]*43+[6]*43+[7]*30   # reparto de minimos publicado para 13003133
# etiquetas y formas elegidas por calibracion con las cifras publicadas de los dos metodos del proyecto
CFG=dict(
 una=dict(n=[2,3],formas=['x?','?x','?x?']),
 dos=dict(n=[2,3],formas=['x?','?x','?x?','x?x','xx?','?xx','xx','?x?x','x?x?']),
 ancha=dict(n=[2,3,4],formas=['?x?','?x?x','x?x?','?x?x?','x?x?x','?xx?']),
 perfil=dict(n=[3,4],formas=['x?','?x']),
 tarde=dict(n=[2,3],formas=['x?','?x']*3+['?x?']))
def llena(r,m,f):return ''.join('x' if c=='x' else chr(65+r.randrange(m)) for c in f)
def crudo(r,fam,m,c):
    n=c['n'];F=c['formas']
    if fam in('una','dos','ancha'):
        P=[tuple(r.choice(F) for _ in range(n)) for _ in range(m)]
        if len(set(P))<m:return None
        return [[llena(r,m,f) for f in q] for q in P]
    if fam=='perfil':
        # pocos perfiles visibles repartidos entre todos los estados
        base=[tuple(r.choice(F) for _ in range(n)) for _ in range(2)]
        P=[base[i%2] for i in range(m)];r.shuffle(P)
        return [[llena(r,m,f) for f in q] for q in P]
    # tarde: un perfil comun; solo el ultimo estado de una cadena difiere
    b=[r.choice(F) for _ in range(n)];p=[]
    for s in range(m):
        q=[''.join('x' if c=='x' else chr(65+r.randrange(s+1)) for c in f) for f in b]
        if s<m-1:
            e=r.randrange(n);q[e]=''.join('x' if c=='x' else chr(65+s+1) for c in b[e])
        else:
            e=r.randrange(n);q[e]=llena(r,m,r.choice([f for f in F if f!=b[e]]))
        p.append(q)
    return p
def lote(fam,seed,k,cfg=None,tam=None):
    r=random.Random(f'{fam}-{seed}');base=cfg or CFG[fam];vis=set();sal=[]
    while len(sal)<k:
        m=tam or r.choice(TAM);c=dict(base,n=r.choice(base['n']))
        while True:
            p=crudo(r,fam,m,c)
            if p and len(minimiza(p))==m and str(minimiza(p)) not in vis:break
        vis.add(str(minimiza(p)));sal.append(p)
    return sal
