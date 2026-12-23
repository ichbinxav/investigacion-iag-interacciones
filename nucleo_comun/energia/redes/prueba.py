import numpy as np, json, time
t0=time.time()
P0,PBB,TR,PA,POUT=.22,.16,64*1.47e-3,64*3.81e-3,1-(.22+.16+64*(1.47e-3+3.81e-3))
SENAL=.10                       # SUPUESTO: fracción de tiempo con señalización que impide apagar los amplificadores
def pot(u,simb=True):           # potencia relativa de una radio encendida con carga u
    act=np.minimum(1,u+SENAL) if simb else 1.
    return P0+PBB+TR+PA*act+POUT*u
def demanda(sem,S=200,D=14):    # en unidades de una portadora; total disponible = 3
    r=np.random.default_rng(sem); T=D*288; h=(np.arange(T)%288)/12; dia=np.arange(T)//288
    fase=r.normal(0,1.5,S); pico=np.clip(r.lognormal(np.log(1.),.55,S),.1,2.9)
    perfil=.12+.88*np.clip(.5+.5*np.cos((h[:,None]-19-fase)*np.pi/12),0,1)**1.3
    fin=np.where((dia%7>=5)[:,None],r.uniform(.6,1.2,S),1.)
    x=np.zeros((T,S)); z=np.zeros(S); s=r.uniform(.08,.3,S)
    for t in range(T): z=.9*z+np.sqrt(1-.81)*r.normal(size=S); x[t]=z
    return np.minimum(pico*perfil*fin*np.exp(s*x-s*s/2),3.)
def coste(d,n):                 # n portadoras encendidas; la carga se reparte por igual
    u=np.minimum(d/n,1); return n*pot(u)+(3-n)*P0
def dano(d,n): return (d>.9*n)&(d<=2.7)
def simula(d,regla,par,cada=1,n0=3):   # par: (G,...) rejilla; la decisión usa solo el intervalo anterior
    T,S=d.shape; G=len(par); n=np.full((G,S),n0); E=np.zeros((G,S)); H=np.zeros((G,S)); N=0.
    a=par[:,0:1]; b=par[:,1:2]
    for t in range(T):
        if t and t%cada==0:
            q=d[t-1][None]
            if regla=='umbral':
                u=np.minimum(q/n,1); n=np.clip(n-(u<a)+(u>b),1,3)
            else:
                sube=np.clip(np.ceil(q*a/.9),1,3); baja=np.clip(np.ceil(q*a*b/.9),1,3)
                n=np.where(sube>n,sube,np.where(baja<n,baja,n)).astype(int)
        E+=coste(d[t],n); H+=dano(d[t],n)
    return E/T,H/T
def unico(E,H,tope=.001):
    ok=H.mean(1)<=tope; e=np.where(ok,E.mean(1),9e9); return int(e.argmin())
def reparte(E,H,tope=.001):     # E + lambda*daño, lambda por bisección
    lo,hi=0.,1e5; j=np.arange(E.shape[1])
    for _ in range(50):
        m=(lo+hi)/2; g=(E+m*H).argmin(0)
        if H[g,j].mean()<=tope: hi=m
        else: lo=m
    return (E+hi*H).argmin(0)
U=np.array([(a,b) for a in (.02,.05,.1,.15,.2,.25,.3,.35,.4,.45) for b in (.3,.4,.5,.6,.7,.8) if b>a+.05])
M=np.array([(m,h) for m in (1.,1.1,1.2,1.35,1.5,1.75,2.,2.5,3.,4.) for h in (1.,1.15,1.4)])
out=[]
for sem in (1,2,3):
    d=demanda(sem); A,X=d[:2016],d[2016:]; j=np.arange(d.shape[1]); f={}
    def pon(k,e,h,**o): f[k]=dict(E=float(e.mean()),dano=float(h.mean()),peor=float(h.max()),**o)
    e=(3*pot(X/3,False)).mean(0); pon('sin_ahorro',e,e*0)
    e=coste(X,3).mean(0); pon('solo_simbolos',e,e*0)
    n=np.clip(np.ceil(X/.9),1,3); pon('oraculo',coste(X,n).mean(0),dano(X,n).mean(0))
    for nom,regla,P,cada in (('umbral','umbral',U,1),('margen_5','m',M,1),('margen_15','m',M,3),('margen_60','m',M,12)):
        E,H=simula(A,regla,P,cada); Ex,Hx=simula(X,regla,P,cada); Es,Hs=simula(np.minimum(X*1.2,3),regla,P,cada)
        g=unico(E,H); k=reparte(E,H)
        pon(nom+'_unico',Ex[g],Hx[g],par=P[g].tolist(),mas20_E=float(Es[g].mean()),mas20_dano=float(Hs[g].mean()))
        pon(nom+'_por_sitio',Ex[k,j],Hx[k,j],mas20_E=float(Es[k,j].mean()),mas20_dano=float(Hs[k,j].mean()))
    out.append(dict(semilla=sem,carga_media=float(X.mean()/3),r=f)); json.dump(out,open('resultados.json','w'),indent=1)
    print('semilla',sem,'carga',round(X.mean()/3,3))
    for k,v in f.items(): print(f"{k:22s} E={v['E']:.4f} vs umbral {100*(1-v['E']/f.get('umbral_unico',v)['E']):6.1f}%  vs simbolos {100*(1-v['E']/f['solo_simbolos']['E']):6.1f}% dano={100*v['dano']:.3f}% peor={100*v['peor']:.2f}% +20%:{100*v.get('mas20_dano',0):.3f}%",v.get('par',''))
# Baliza periódica en celda vacía, modelo de 3GPP TR 38.864 (borrador), conjunto 1
print('baliza')
B=[]
for cat,mic,act,sue in ((1,55,280,((25,6,90),(1,50,1000))),(2,5.5,32,((2.1,640,1088),(1,10000,17000)))):
    on=mic+.16*(act-mic)        # SUPUESTO: escala lineal con la fracción 0,16 de señal
    for T in (20,40,80,160,320,640,1280):
        ops=[('micro',(2*on+(T-2)*mic)/T)]+[(q,(2*on+(T-2)*p+e)/T) for q,(p,tt,e) in zip(('ligero','profundo'),sue) if T-2>=tt]
        m=min(ops,key=lambda z:z[1]); B.append((cat,T,m[0],round(m[1],2))); print(*B[-1])
json.dump(B,open('baliza.json','w')); print('segundos',round(time.time()-t0,1))
