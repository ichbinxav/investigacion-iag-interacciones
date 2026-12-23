"""Enchufe bueno: el parentesco vive DENTRO de un lenguaje que devuelve la mezcla ya pesada. nucleo.py no cambia ni una linea."""
import sys, os, math, importlib.util
import numpy as np
A=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('e1',A+'/03_enchufe.py'); E1=importlib.util.module_from_spec(sp); sp.loader.exec_module(E1); N,orb,Tab,Tablas,Mundo=E1.N,E1.orb,E1.Tab,E1.Tablas,E1.Mundo
# ---------- ENCHUFE (20 lineas)
class Mezcla(Tab):
    def __init__(s,G,post,tab): s.G,s.post,s.t,s.bits=G,post,tab,1.
    def logp(s,z,u,o): return math.log(max(1e-9,s.G[3*u[0]+u[1],o[0]]))
class Parientes:
    nombre='tablas'; modo='parentesco'
    def aplica(s,f): return True
    def pesos(s,mem):
        H=mem.setdefault('h',[]); L=len(H)                              # H[i]: 0/1 en cada universo POSTERIOR al nacimiento de la pieza i
        if s.modo=='nada' or not L: return np.r_[np.zeros(L),1.]
        if s.modo=='uniforme': return np.full(L+1,1/(L+1))
        if s.modo=='mitad': return np.r_[np.full(L,.5/L),.5]
        v=[e for h in H for e in h]; g=(sum(v)+.25)/(len(v)+5); q=np.array([(sum(h)+2*g)/(len(h)+2) for h in H]); q*=min(1,.95/q.sum()); return np.r_[q,1-q.sum()]
    def ajusta(s,E,f,mem,seg):
        C=np.zeros((9,3)); [C.__setitem__((3*u[0]+u[1],o[0]),C[3*u[0]+u[1],o[0]]+1) for e in E for u,o in e[1:]]
        lc=C*math.log(.95)+(C.sum(1,keepdims=True)-C)*math.log(.025); ev=[np.mean([math.exp(lc[range(9),t].sum()) for t in o]) for o in mem.get('bib',[])]+[np.exp(lc).mean(1).prod()]
        p=s.pesos(mem)*ev; p/=p.sum(); B=np.exp(lc); G=p[-1]*B/B.sum(1,keepdims=True)
        for o,x in zip(mem.get('bib',[]),p):
            w=np.array([math.exp(lc[range(9),t].sum()) for t in o]); w*=x/w.sum()
            for t,y in zip(o,w): G[range(9),t]+=y
        return [Mezcla(.925*G+.025,p,tuple(int(x) for x in G.argmax(1)))]
    def recuerda(s,m,E,mem):
        for i,h in enumerate(mem['h']): h.append(int(m.post[i]>.5))
        if m.post[-1]>.5 and not any(m.t in o for o in mem.setdefault('bib',[])): mem['bib'].append(orb(m.t)); mem['h'].append([])
# ---------- prueba
if __name__=='__main__':
    a,b,pr=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); R={}
    def mez(modo): l=Parientes(); l.modo=modo; return l
    for nom,f in [('nucleo actual, piezas sueltas',Tablas)]+[('mezcla '+k,(lambda k:lambda:mez(k))(k)) for k in ('nada','uniforme','mitad','parentesco')]:
        V=[]
        for i in range(a,b):
            r=np.random.default_rng([9,i]); fam=[tuple(int(x) for x in r.integers(0,3,9)) for _ in range(4)]; m=N.PhiCore([f()],i,elige=False); v=[]
            for u in range(16):
                t=fam[r.integers(4)] if r.random()<pr else tuple(int(x) for x in r.integers(0,3,9)); o=orb(t); t=o[r.integers(len(o))]
                v.append(N.examina(Mundo(t,np.random.default_rng([i,u])),m,n=14 if u>7 else 60,paseos=4)['acierto']); m.acaba()
            V.append(np.mean(v[8:]))
        R[nom]=np.array(V); d=R[nom]-R['nucleo actual, piezas sueltas']; e=R[nom]-R.get('mezcla uniforme',R[nom]); print(f'parientes {pr}: {nom:30s} acierto con 14 obs {100*np.mean(V):.1f} +-{100*np.std(V)/len(V)**.5:.1f} | contra nucleo actual {100*d.mean():+.2f} +-{100*d.std()/len(d)**.5:.2f} | contra uniforme {100*e.mean():+.2f} +-{100*e.std()/len(e)**.5:.2f}')
