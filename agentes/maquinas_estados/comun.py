"""Semantica, equivalencia y contador propios (reescritos; no son los archivos perdidos)."""
from collections import deque
def salida(p,w,q=0):
    "F_q(w) con posiciones como valores; de derecha a izquierda, solo estados necesarios"
    n=len(w)
    if not n:return ()
    nec=[{q}]
    for a in w[:-1]:
        nec.append({ord(c)-65 for s in nec[-1] for c in p[s][a] if c!='x'})
    sig={}
    for i in range(n-1,-1,-1):
        act={}
        for s in nec[i]:
            y=[]
            for c in p[s][w[i]]:
                if c=='x':y.append(i)
                elif i+1<n:y+=sig[ord(c)-65]
            act[s]=y
        sig=act
    return tuple(sig[q])
def forma(r):return ''.join('x' if c=='x' else '?' for c in r)
def equivalentes(p,q):
    "producto de pares: None si equivalentes; si no, camino de etiquetas testigo"
    vis={(0,0)};co=deque([(0,0,())])
    while co:
        a,b,w=co.popleft()
        for e,(r,s) in enumerate(zip(p[a],q[b])):
            if forma(r)!=forma(s):return w+(e,0)
            for c,d in zip(r,s):
                if c!='x':
                    t=(ord(c)-65,ord(d)-65)
                    if t not in vis:vis.add(t);co.append((*t,w+(e,)))
    return None
def minimiza(p):
    "alcanzables + refinamiento; numeracion en anchura"
    viv=[0]
    for s in viv:
        for r in p[s]:
            for c in r:
                if c!='x' and ord(c)-65 not in viv:viv.append(ord(c)-65)
    et={s:0 for s in viv}
    while True:
        nom={};nu={}
        for s in viv:
            k=tuple(tuple(-1 if c=='x' else et[ord(c)-65] for c in r) for r in p[s])
            nu[s]=nom.setdefault(k,len(nom))
        if nu==et:break
        et=nu
    rep={}
    for s in viv:rep.setdefault(et[s],s)
    return [[''.join('x' if c=='x' else chr(65+et[ord(c)-65]) for c in r) for r in p[rep[k]]] for k in range(len(rep))]
