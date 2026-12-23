"""Puntuacion de cada familia frente a una verosimilitud escrita aparte por un revisor. Imprime el mayor desacuerdo en nats. Uso: prueba_cuentas.py semilla casos"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import math, numpy as np, motor as N, mundos_practica as W
K=5
def datos(r,n,f,e,prev0=.07):
    "n filas al azar (s, previo, accion previa, paso) y salida f con ruido e"
    X=np.zeros((n,13),int); X[:,:5]=r.integers(5,size=(n,5)); X[:,5:10]=r.integers(5,size=(n,5)); X[:,10]=r.integers(6,size=n); X[:,11]=r.integers(1,14,size=n)
    z=r.random(n)<prev0; X[z,5:10]=5; X[z,10]=6; X[z,11]=0
    y=np.array([f(x) for x in X])%5; q=r.random(n)<e; y=np.where(q,r.integers(5,size=n),y); return X,y

# verosimilitud independiente: fila a fila, con la definicion escrita en la cabecera del motor
def uval(m,k,x):
    if k<71:
        q,a,b=N.BAS[k]; s=x[:5]
        return {'lin':lambda:a*s[b]%5,'0':lambda:0,'+':lambda:(s[a]+s[b])%5,'-':lambda:(s[a]-s[b])%5,'*':lambda:s[a]*s[b]%5,'max':lambda:max(s[a],s[b]),'min':lambda:min(s[a],s[b])}[q]()
    if k<76: return x[5+k-71]
    p,v=m.defs[k-76]; P=m.lib[p].P[tuple(x[j] for j in v)]; return int(P.argmax()) if P.max()>.75 else 5
def cond(d,x):
    q,a,t=N.CON[d]
    return {'>=':lambda:x[a]>=t and x[a]<5,'==':lambda:x[a]==t,'xx':lambda:x[a]==x[t],'pa':lambda:x[10]==a,'t':lambda:x[11]%a==t}[q]()
def ll(m,h,X,y):
    f,d=h[1],h[2]; lh,lm=math.log(1-m.e+m.e/5),math.log(m.e/5); L5=math.log(.2); s=0.; up=lambda u:-math.log(76) if u<76 else m.up[u-76]
    hit=lambda v,t:L5 if v is None else (lh if v%5==t else lm)
    U=lambda k,x:(lambda z:None if z==5 else z)(uval(m,k,x)); add=lambda a,c:None if a is None else a+c
    lw=m.w[f]
    if f in('cat','pieza'): return lw+up(d[0])-math.log(5)+sum(hit(add(U(d[0],x),d[1]),t) for x,t in zip(X,y))
    if f in('ap','app'): return lw+up(d[0])-math.log(5)+sum(hit(None if U(d[0],x) is None else x[(U(d[0],x)+d[1])%5],t) for x,t in zip(X,y))
    if f in('gb','gp','gg'):
        for x,t in zip(X,y): a,b=U(d[1],x),U(d[2],x); s+=L5 if a is None or b is None else hit(int(N.GG[d[0]][a,b]),t)
        return lw+up(d[1])+up(d[2])+s+(N.LG[d[0]] if f!='gg' else -math.log(len(N.GP)))
    if f in('pg','pt'):
        k,u,(hh,c1,c,q)=d; p=m.lib[k]; ot=N.PERM[p.n-1][q]
        for x,t in zip(X,y):
            a=U(u,x)
            if a is None: s+=L5; continue
            g=[x[j] for j in ot]; g.insert(hh,(a+c1)%5); s+=math.log(p.P[tuple(g)][(t-c)%5]*(1-m.e)+m.e/5)
        return lw+up(u)+math.log(p.usos/sum(q.usos for q in m.lib))-math.log(p.n*25*len(N.PERM[p.n-1]))+s
    if f in('ib','ip'):
        return lw-math.log(len(N.CON))+up(d[1][0])+up(d[2][0])-2*math.log(5)+sum(hit(add(U(r[0],x),r[1]),t) for x,t in zip(X,y) for r in [d[1] if cond(d[0],x) else d[2]])
    if f=='ci':
        u,k,th=d[0]
        def c(x): a=U(u,x); return a is not None and (a+k)%5>=th
        return lw-math.log(10)+up(u)+up(d[1][0])+up(d[2][0])-2*math.log(5)+sum(hit(add(U(r[0],x),r[1]),t) for x,t in zip(X,y) for r in [d[1] if c(x) else d[2]])
    # tablas nuevas: se integra casilla a casilla con los datos de cada una
    cel={}; ar=len(d[0][1]) if d[0][0]=='s' else 2
    for x,t in zip(X,y):
        if d[0][0]=='u':
            a=U(d[0][1],x)
            if a is None: s+=L5; continue
            g=(a,*[x[j] for j in d[0][2:]])
        else: g=tuple(x[j] for j in d[0][1])
        if f=='ni':
            n=len(N.CON); c=cond(d[1]%n,x)
            if d[1]>=n: c=not c
            if not c: s+=hit(add(U(d[2][0],x),d[2][1]),t); continue
            e=range(5)
        elif f=='nci':
            z=cel.setdefault(g,np.zeros(2)); z+=[hit(add(U(r_[0],x),r_[1]),t) for r_ in (d[1],d[2])]; continue
        elif f=='nap': e=x[:5]
        elif d[1] is None: e=range(5)
        else:
            b=U(d[1][1],x)
            if b is None: s+=L5; continue
            e=[int(N.GG[d[1][0]][v,b]) for v in range(5)]
        cel.setdefault(g,np.zeros(5)); cel[g]+=[lh if q==t else lm for q in e]
    s+=sum(math.log(np.exp(z).mean()) if z.max()>-600 else (z.max()+math.log(np.exp(z-z.max()).mean())) for z in cel.values())
    lv=-math.log(math.comb(5,ar))
    if f=='n2u': pr=-math.log(5*(50+5))
    elif f=='n3u': pr=-math.log(10*(50+5))
    elif f=='nci': pr=lv+math.log(2)+up(d[1][0])+up(d[2][0])-2*math.log(5)
    elif f=='nap': pr=lv-(ar-2)
    elif f=='ni': pr=lv-math.log(2*len(N.CON))+up(d[2][0])-math.log(5)
    elif f in('n2g','n3g'): pr=lv+N.LG[d[1][0]]+math.log(5)+up(d[1][1])
    else: pr=lv
    return lw+pr+s
r=np.random.default_rng(int(sys.argv[1])); L=W.biblioteca(r); res={}
for caso in range(int(sys.argv[2])):
    m=N.Maquina('inventora',caso)
    for T in [L[i] for i in (0,3,4)]:                    # piezas a medio saber: 1 dato por casilla en el 70 % de ellas
        z=np.zeros(T.shape+(5,)); q=r.random(T.shape)<.7; v=T[q]; z[q]=np.where(np.arange(5)==v[:,None],math.log(.93),math.log(.0175)); m.lib.append(N.Pieza(z,float(r.integers(1,5))))
    m.nuevo_mundo(); m.e=float(r.choice([.004,.05,.1,.15])); n=[40,75,170][caso%3]
    f=[lambda x:int(r.integers(5)), W.usa(L[5],(0,3),1)][caso%2]; g=(lambda x:f(x)) if caso%2==0 else (lambda x:f(x[:5],None,0,0))
    X,y=datos(r,n,g,m.e); U=m.vals(X); H=[]; m._cuenta=lambda h,X_,y_,U_:H.extend(h) or h; m.ajusta(X,y,U)
    for h in H:
        t=ll(m,h,X,y); a=res.setdefault(h[1],[0,0.,None]); a[0]+=1
        if abs(t-h[0])>abs(a[1]): a[1]=h[0]-t; a[2]=(caso,n,round(m.e,3),h[2] if len(str(h[2]))<80 else '')
for f in N.FAM: print(f,res.get(f))
