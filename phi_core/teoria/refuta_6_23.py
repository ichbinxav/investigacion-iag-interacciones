"""Refuta 23: la 'curva' del enchufe usa la primera marca tras la que no vuelve a fallar HASTA B. Si despues falla, el intervalo no encaja y el certificado se desmiente."""
import sys, os, math, importlib.util, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('e23',os.path.join(AQ,'23_enchufe.py')); E=importlib.util.module_from_spec(s); s.loader.exec_module(E)
class M:
    "maquina de mentira: sabe en las marcas que diga el guion"
    def __init__(s,g): s.g=g
    def nuevo(s,f): s.n=0
    def explora(s,w,k): s.n+=k
class W: forma=None
sabe=lambda m,w: m.n in m.g
P=(20,40,80,160,300); G=P+(600,1200)
a=M({20,40,80,160,300}); b=M({40,80,160,300,600,1200}); u=[W()]*3     # a olvida despues de 300
for p in (P,G): x,y=E.curva(a,u,sabe,p),E.curva(b,u,sabe,p); print('B',p[-1],x,y,'area',E.area(x,p[-1]),E.area(y,p[-1]),'gana a:',E.gana(x,y,p[-1],3),'gana b:',E.gana(y,x,p[-1],3))
# frecuencia: maquinas que olvidan con probabilidad q en cada marca
for q in (0,.02,.05,.1):
    r=np.random.default_rng(1); n=mal=nd=md=0
    for _ in range(4000):
        C=[]
        for _ in 'ab':
            t=2**(r.uniform(3,7)+r.normal(0,1.5,15)); g=[{m for m in G if m>=c and r.random()>=q} for c in t]; C.append([[ (lambda L: (next((L[i] for i in range(len(L)) if all(z in h for z in L[i:])),None)))(p) for h in g] for p in (P,G)])
        (x,X),(y,Y)=C; i,j=E.area(x,300),E.area(y,300); I,J=E.area(X,1200),E.area(Y,1200); s=(i[0]>j[1])-(j[0]>i[1]); T=(sum(I)>sum(J))-(sum(J)>sum(I)); n+=s!=0; mal+=s*T<0
        s=E.gana(x,y,300,3)-E.gana(y,x,300,3); nd+=s!=0; md+=s*T<0
    print(f'olvido {q}: intervalo decide {n}, desmentidas {mal}; certificado decide {nd}, desmentidas {md}')
