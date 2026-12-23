"""RECONSTRUCCION de las cuatro utilidades que compact_check.py importa del archivo perdido finite_audit.py."""
from comun import salida
from inquire import access
def _program_size(p):
    if not isinstance(p,(list,tuple)) or not 1<=len(p)<=26:return 0
    n=len(p[0]) if p[0] else 0
    for q in p:
        if len(q)!=n:return 0
        for r in q:
            if 'x' not in r or any(c!='x' and not 0<=ord(c)-65<len(p) for c in r):return 0
            if any(a!='x' and b!='x' for a,b in zip(r,r[1:])):return 0
    return n
def _access(p):
    "reps: estado -> primer camino; back: (camino hijo, camino del representante de destino)"
    try:reps,edges=access(p)
    except Exception:return {},[]
    return dict(enumerate(reps)),edges
def _matches(p,w,y):return tuple(y)==salida(p,w)
def _project(raw,camino):
    y=raw
    for i,(_,g) in enumerate(camino):
        k=0;b=[]
        for v in y:
            if v==i:k+=1
            elif k==g:b.append(v)
        y=b
    return tuple(v-len(camino) for v in y)
