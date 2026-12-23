"""Enchufe del parentesco al nucleo (sin tocar nucleo.py) y prueba con un lenguaje de juguete de tablas 3x3."""
import sys, os, math, itertools, importlib.util
import numpy as np
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sp=importlib.util.spec_from_file_location('nucleo',A+'/nucleo.py'); N=importlib.util.module_from_spec(sp); sp.loader.exec_module(N)
# ---------- ENCHUFE (lo unico que habria que llevar al nucleo)
class Parentesco:
    "h[pieza] = lista de 0/1: encajo o no en cada universo COMPROBADO POSTERIOR a su nacimiento"
    def __init__(s): s.h={}
    def q(s):
        v=[e for h in s.h.values() for e in h]; g=(sum(v)+.25)/(len(v)+5); q={p:(sum(h)+2*g)/(len(h)+2) for p,h in s.h.items()}; t=sum(q.values()); return {p:x*min(1,.95/t) for p,x in q.items()} if q else {}
    def pre(s,m):
        "log del peso previo de un modelo; se suma en piensa() en lugar de log(exito/suma)"
        q=s.q(); p=getattr(m,'pieza',None); return math.log(q[p]/m.enchufes) if p in q else math.log(1-sum(q.values()))
    def vale(s,p,q0):
        "parentesco en bits con el proximo universo, antes de observarlo; 0 si no supera a la casualidad"
        q=s.q()[p]; return q*math.log2(q/q0)+(1-q)*math.log2((1-q)/(1-q0)) if q>q0 else 0.
    def acaba(s,usada,nueva):
        for p,h in s.h.items(): h.append(int(p==usada))
        if usada is None and nueva is not None: s.h[nueva]=[]
# ---------- juguete
PERM=list(itertools.permutations(range(3))); orb=lambda t:sorted({tuple(p[t[3*b+a] if w else t[3*a+b]] for a in range(3) for b in range(3)) for p in PERM for w in (0,1)})
class Tab:
    def __init__(s,t,bits,pieza=None,enchufes=1): s.t,s.bits,s.pieza,s.enchufes=t,bits,pieza,enchufes
    def inicia(s,o): return o
    def avanza(s,z,u,o): return o
    def predice(s,z,u): return (s.t[3*u[0]+u[1]],)
    def logp(s,z,u,o): return math.log(.95 if o[0]==s.t[3*u[0]+u[1]] else .025)
    def texto(s): return str(s.t)
class Tablas:
    nombre='tablas'
    def aplica(s,f): return True
    def ajusta(s,E,f,mem,seg):
        C=np.zeros((9,3))
        for e in E:
            for u,o in e[1:]: C[3*u[0]+u[1],o[0]]+=1
        M=[Tab(tuple(int(x) for x in C.argmax(1)),9*math.log2(3))]
        M[0].usados=math.log2(3)*int((C.sum(1)>0).sum())   # solo se paga lo que los datos obligaron a escribir
        P=sorted(((-sum(C[i,x] for i,x in enumerate(t)),p,t) for p,o in enumerate(mem.get('bib',[])) for t in o))[:6]
        return M+[Tab(t,math.log2(len(mem['bib'][p])),p,len(mem['bib'][p])) for _,p,t in P]
    def recuerda(s,m,E,mem):
        if not any(m.t in o for o in mem.setdefault('bib',[])): mem['bib'].append(orb(m.t))
class Mundo:
    tol=0; forma=dict(entrada=[(0,2,True)]*2,salida=['entero'])
    def __init__(s,t,r): s.t,s.r=t,r
    def limpio(s,u): return (s.t[3*u[0]+u[1]],)
    def reset(s): return (0,)
    def step(s,u): x=s.limpio(u)[0]; return (x if s.r.random()>.05 else int((x+s.r.integers(1,3))%3),)
class PhiP(N.PhiCore):
    mal=False   # mal=True: primera version, que fallo (la ley base solo pagaba 0.1 de sus bits y la pieza todos)
    vistos=True # False: segunda version, que fallo mas (la base pagaba casillas que nadie habia visto)
    def __init__(s,**k): super().__init__(**k); s.par=Parentesco()
    def piensa(s):
        "mismo nucleo; cambia solo el peso previo (se mete en bits, que piensa multiplica por -.1*ln2)"
        l=s.L[0]; aj=type(l).ajusta
        def nuevo(E,f,mem,seg):
            M=aj(l,E,f,mem,seg)
            for m in M: m.bits=(-s.par.pre(m)/math.log(2)+((m.usados if s.vistos else m.bits) if m.pieza is None else 0))/.1 if not s.mal else -s.par.pre(m)/(.1*math.log(2))+(m.bits if m.pieza is None else 0)
            return M
        l.ajusta=nuevo; super().piensa()
    def acaba(s):
        n=len(s.mem['tablas'].get('bib',[])); super().acaba()
        if s.estado=='fiable':
            B=s.mem['tablas'].get('bib',[]); t=s.C[0][1].t; j=next((i for i,o in enumerate(B) if t in o),None); s.par.acaba(j if j is not None and j<n else None, j if len(B)>n else None)
class PhiB(PhiP):
    "control: cobra todos los bits, sin parentesco (todas las piezas y la base pesan igual)"
    def __init__(s,**k): super().__init__(**k); s.par.pre=lambda m:0. if m.pieza is None else -math.log(m.enchufes)
class Mal1(PhiP): mal=True
class Mal2(PhiP): vistos=False
if __name__=='__main__':
    R={}
    a,b,pr=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
    if 1:
        for nom,cl in (('sin memoria',lambda i:N.PhiCore([Tablas()],i,memoria=False,elige=False)),('nucleo actual',lambda i:N.PhiCore([Tablas()],i,elige=False)),('con parentesco',lambda i:PhiP(lenguajes=[Tablas()],semilla=i,elige=False)),('igual para todas',lambda i:PhiB(lenguajes=[Tablas()],semilla=i,elige=False)),('version 1 (mal)',lambda i:Mal1(lenguajes=[Tablas()],semilla=i,elige=False)),('version 2 (mal)',lambda i:Mal2(lenguajes=[Tablas()],semilla=i,elige=False))):
            V=[]
            for i in range(a,b):
                r=np.random.default_rng([9,i]); fam=[tuple(int(x) for x in r.integers(0,3,9)) for _ in range(4)]; m=cl(i); v=[]
                for u in range(16):
                    t=fam[r.integers(4)] if r.random()<pr else tuple(int(x) for x in r.integers(0,3,9)); o=orb(t); t=o[r.integers(len(o))]
                    v.append(N.examina(Mundo(t,np.random.default_rng([i,u])),m,n=14 if u>7 else 60,paseos=4)['acierto']); m.acaba()
                V.append(np.mean(v[8:]))
            R[pr,nom]=np.array(V); d=R[pr,nom]-R[pr,'nucleo actual'] if (pr,'nucleo actual') in R else np.zeros(1); print(f'parientes {pr}: {nom:15s} acierto con 14 obs {100*np.mean(V):.1f} +-{100*np.std(V)/len(V)**.5:.1f} | contra nucleo actual {100*d.mean():+.2f} +-{100*d.std()/len(d)**.5:.2f}')
