"""python 23_experimento.py real VARIANTE SALIDA.json | juzga SALIDA.json... | simula"""
import sys, os, json, copy, math, time, importlib.util
import numpy as np
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(A))
s=importlib.util.spec_from_file_location('e',os.path.join(A,'23_enchufe.py')); e=importlib.util.module_from_spec(s); s.loader.exec_module(e)
PASOS=(10,20,40,80,160)
class Mundo:
    "ajenidad d = ingredientes que no estaban en los universos de rodaje: 1 cuadrado, 2 memoria, 3 excepcion por zona, 4 tabla al azar con estado"
    forma=dict(entrada=[(0,6,True)],salida=['entero'])
    def __init__(s,d,sem):
        r=np.random.default_rng([23,d,sem]); s.d=d; s.a,s.b,s.c,s.m,s.k=(int(r.integers(1,7)) for _ in range(5)); s.T=r.integers(0,7,(7,7)); s.y=0
    def reset(s): s.y=0; return (0,)
    def limpio(s,u):
        x=u[0]
        if s.d==4: return (int(s.T[s.y,x]),)
        y=s.a*x+s.b+(s.c*x*x if s.d>=1 else 0)+(s.m*s.y if s.d>=2 else 0)
        if s.d>=3 and x>4: y=s.k*x+s.y
        return (int(y%7),)
    def step(s,u): o=s.limpio(u); s.y=o[0]; return o
def sabe(m,w):
    w=copy.copy(w); r=np.random.default_rng(9); ok=0
    for _ in range(12):
        L=m.predictor(); z=L.inicia(w.reset())
        for _ in range(10): u=(int(r.integers(0,7)),); v=w.limpio(u); ok+=L.predice(z,u)==v; z=L.avanza(z,u,w.step(u))
    return ok>=108
def real(var,sal):
    "sal = ruta; se guarda un trozo por nivel y se sigue donde se quedo (ordenes cortas)"
    import nucleo
    op=dict(seg=.25); T=[l for x in nucleo.carga('lenguajes','LENGUAJES') for l in x]
    if var=='sin memoria': op['memoria']=False
    if var=='sin elegir': op['elige']=False
    if var.startswith('solo '): T=[l for l in T if l.nombre==var[5:]]
    m=nucleo.PhiCore(lenguajes=T,**op)
    for i in range(3): w=Mundo(0,100+i); m.nuevo(w.forma); m.explora(w,60); m.acaba()
    C=json.load(open(sal))[1] if os.path.exists(sal) else []; t=time.time()
    while len(C)<15 and time.time()-t<9:
        C+=e.curva(copy.deepcopy(m),[Mundo(len(C)//3,len(C)%3)],sabe,PASOS); json.dump([var,C],open(sal,'w'))
    print(var,C,round(time.time()-t,1),'s',flush=True)
def logA(C,B): return -sum(math.log(min(c or B,B)) for c in C)/len(C)
def juzga(fs):
    D=dict(json.load(open(f)) for f in fs); B=PASOS[-1]
    for k,C in D.items(): print('%-14s resueltos por nivel %s  V1=[%.4f,%.4f]  V0.5=[%.3f,%.3f]  -log: B160 %.2f  B1e6 %.2f'%(k,[sum(c is not None for c in C[3*i:3*i+3]) for i in range(5)],*e.area(C,B,1.),*e.area(C,B,.5),logA(C,160),logA(C,1e6)))
    N=list(D)
    for i,a in enumerate(N):
        for b in N[i+1:]:
            x,y=D[a],D[b]; f=[np.sign(round(logA(x,q)-logA(y,q),9)) for q in (160,1e3,1e4,1e6)]
            print('%-14s / %-14s certificado %s   signo del area log con tope 160,1e3,1e4,1e6: %s'%(a,b,'gana 1o' if e.gana(x,y,B,3) else 'gana 2o' if e.gana(y,x,B,3) else 'no decide',[int(v) for v in f]))
def simula(R=4000):
    "cuando se examina con tope 64, ¿aguanta el veredicto al dar tope 2^14, y quien resuelve mas universos nuevos con ese tope?"
    r=np.random.default_rng(5); niv=np.repeat(np.arange(5),3); F=[]
    def curva(q): c=2**(q[0]+q[1]*niv+r.normal(0,1,15)); return [None if (x>2**14 or r.random()<q[2]*d/4) else float(max(1,x)) for x,d in zip(c,niv)]
    corta=lambda C,B:[c if c and c<=B else None for c in C]
    for _ in range(R):
        q=[(r.uniform(1,5),r.uniform(.2,2.5),r.uniform(0,.8)) for _ in 'ab']; X,Y=curva(q[0]),curva(q[1]); x,y=corta(X,64),corta(Y,64); nue=[np.mean([c is not None for _ in range(8) for c in curva(z)]) for z in q]
        cert=1 if e.gana(x,y,64,3) else -1 if e.gana(y,x,64,3) else 0
        dif={'area log':(logA(x,64)-logA(y,64),logA(X,2**14)-logA(Y,2**14)),'velocidad p=1':(e.area(x,64,1.)[0]-e.area(y,64,1.)[0],e.area(X,1,1.)[0]-e.area(Y,1,1.)[0]),'velocidad p=1/4':(e.area(x,64,.25)[0]-e.area(y,64,.25)[0],e.area(X,1,.25)[0]-e.area(Y,1,.25)[0]),'num. resueltos':(sum(c is not None for c in x)-sum(c is not None for c in y),sum(c is not None for c in X)-sum(c is not None for c in Y))}
        F.append((cert,dif,nue[0]-nue[1]))
    k=[f for f in F if f[0]]; n=len(k); print('parejas',R,'certificadas',n)
    print('certificado      : cambia con mas tope (medido con p=1) %.2f%%  (p=1/4) %.2f%%  pierde en universos nuevos %.1f%%'%tuple(100*np.mean([f[0]*g(f)<0 for f in k]) for g in (lambda f:f[1]['velocidad p=1'][1],lambda f:f[1]['velocidad p=1/4'][1],lambda f:f[2])))
    for m in F[0][1]:
        for nom,G in (('decide todo',F),('solo las %d mas claras'%n,sorted(F,key=lambda f:-abs(f[1][m][0]))[:n])):
            G=[f for f in G if f[1][m][0]]; print('%-16s %-28s: cambia con mas tope %.2f%%  pierde en universos nuevos %.1f%%'%(m,nom,100*np.mean([f[1][m][0]*f[1][m][1]<0 for f in G]),100*np.mean([f[1][m][0]*f[2]<0 for f in G])))
def intervalos(R=4000):
    "regla del intervalo con p fijo: decide solo si el minimo de uno supera el maximo del otro"
    r=np.random.default_rng(5); niv=np.repeat(np.arange(5),3)
    def curva(q): c=2**(q[0]+q[1]*niv+r.normal(0,1,15)); return [None if (x>2**14 or r.random()<q[2]*d/4) else float(max(1,x)) for x,d in zip(c,niv)]
    P=[[curva((r.uniform(1,5),r.uniform(.2,2.5),r.uniform(0,.8))) for _ in 'ab'] for _ in range(R)]
    for p in (.1,.25,.5,1.,2.):
        for B in (64,512):
            n=mal=0
            for X,Y in P:
                a,b=[e.area([c if c and c<=B else None for c in Z],B,p) for Z in (X,Y)]; s=(a[0]>b[1])-(b[0]>a[1]); n+=s!=0; mal+=s*(e.area(X,2**14,p)[0]-e.area(Y,2**14,p)[0])<0
            print('p=%.2f tope %d: decide %.1f%%, desmentidas al subir el tope %d'%(p,B,100*n/R,mal))
if __name__=='__main__':
    a=sys.argv
    if a[1]=='real': real(a[2],a[3])
    elif a[1]=='juzga': juzga(a[2:])
    elif a[1]=='simula': simula()
    else: intervalos()
