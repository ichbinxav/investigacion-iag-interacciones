import numpy as np, json, sys, time
t00=time.time(); out={}
def guarda(): json.dump(out,open('resultados.json','w'),indent=1,ensure_ascii=False)
# ---------- B: tramo recto, consultas de distancia ----------
R=0.3; T=10.0
def mundo(s):
    g=np.random.default_rng(s); n=g.integers(3,25)
    return g.uniform([-2,-4],[T+2,4],(n,2)), g.uniform(.1,.6,n)
def dist(m,x): return float((np.hypot(m[0][:,0]-x,m[0][:,1])-m[1]).min())
def choca(m):   # exacto: disco contra rectangulo [0,T]x[-R,R]
    dx=np.maximum(np.maximum(-m[0][:,0],m[0][:,0]-T),0); dy=np.maximum(abs(m[0][:,1])-R,0)
    return bool((np.hypot(dx,dy)<=m[1]).any())
clas=lambda d:d-R
strip=lambda d:np.sqrt(max(d*d-R*R,0))
def recorre(m,alc,modo,k=0.):
    """Cubre [0,T]. Devuelve consultas, veredicto."""
    n=0; pend=[(0.,T)]; h=R
    while pend:
        a,b=pend.pop()
        if modo=='avance': x=a
        elif modo=='mitad': x=(a+b)/2
        else: x=min(a+k*h,b)
        d=dist(m,x); n+=1
        if d<=R: return n,True      # el eje pasa a <=R: hay choque
        h=max(alc(d),1e-9)
        if h<1e-4 or n>3000: return n,None
        if x+h<b: pend.append((x+h,b))
        if x-h>a: pend.append((a,x-h))
    return n,False
def minimo(m,e=.005):   # cota inferior de consultas: codicioso con alcance inflado
    x=np.arange(0,T+e,e); d=(np.hypot(m[0][:,0]-x[:,None],m[0][:,1])-m[1]).min(1)+e/2
    h=np.sqrt(np.maximum(d*d-R*R,0)); a=0.;n=0; iz=x-e/2-h; de=x+e/2+h
    while a<T: a=max(de[iz<=a].max(),a+1e-6); n+=1
    return n
pol={'avance d-r':(clas,'avance',0),'mitades d-r':(clas,'mitad',0),'avance franja':(strip,'avance',0),'mitades franja':(strip,'mitad',0)}
aj=[mundo(s) for s in range(500)]
for nom,al in(('d-r',clas),('franja',strip)):
    c={k:sum(recorre(m,al,'mira',k)[0] for m in aj) for k in(.5,.7,.85,1.)}; k=min(c,key=c.get); pol['adelantada '+nom]=(al,'mira',k)
ex=[mundo(s) for s in range(1000,3000)]; ver=[choca(m) for m in ex]
B={'libres':ver.count(False),'k':{q:v[2] for q,v in pol.items() if v[1]=='mira'}}
lib=[m for m,v in zip(ex,ver) if not v]
for q,(al,mo,k) in pol.items():
    r=[recorre(m,al,mo,k) for m in ex]
    B[q]=dict(consultas_todos=sum(x[0] for x in r),consultas_libres=sum(x[0] for x,v in zip(r,ver) if not v),
      dice_libre_y_choca=sum(x[1] is False and v for x,v in zip(r,ver)),dice_choca_y_libre=sum(x[1] is True and not v for x,v in zip(r,ver)),sin_resolver=sum(x[1] is None for x in r))
B['minimo_demostrable_libres']=sum(minimo(m) for m in lib)
out['B']=B; out['seg_B']=time.time()-t00; guarda(); print(json.dumps(B,indent=1,ensure_ascii=False),flush=True)
# ---------- A: cuando volver a mirar ----------
NB=720; TH=np.arange(NB)*2*np.pi/NB; U=np.c_[np.cos(TH),np.sin(TH)]; U2=np.roll(U,-1,0)
RM=12.; W=1.6; VN=1.5; AC=3.; DT=.05; M=.05; SEG=20.
def escena(s,dens,fac=1.):
    g=np.random.default_rng([s,dens]); ne,nm=[(6,1),(15,3),(30,8)][dens]
    pe=np.c_[g.uniform(-5,55,ne),g.choice([-1,1],ne)*g.uniform(2.2,8,ne)]
    pm=np.c_[g.uniform(4,55,nm),g.uniform(-8,8,nm)]; an=g.uniform(0,2*np.pi,nm); ve=g.uniform(.3,1,nm)*W*fac
    P=np.r_[pe,pm]; V=np.r_[np.zeros((ne,2)),np.c_[np.cos(an),np.sin(an)]*ve[:,None]]
    return P,V,np.r_[g.uniform(.2,.6,ne),np.full(nm,.25)],g
def barrido(P,r,x,g):
    q=P-[x,0]; b=q@U.T; c=(q**2).sum(1)[:,None]-r[:,None]**2; D=b*b-c
    t=np.where((D>=0)&(b>0),b-np.sqrt(np.maximum(D,0)),RM); z=np.clip(t.min(0)+g.uniform(-.03,.03,NB),.0,RM)
    m=np.minimum(z,np.roll(z,-1)); A=m[:,None]*U; Bb=m[:,None]*U2
    return np.r_[A,Bb]+[x,0],np.r_[Bb,np.roll(A,-1,0)]+[x,0]
def pseg(p,a,ab,l2):
    t=np.clip(((p-a)*ab).sum(-1)/l2,0,1); return np.hypot(*(p-a-t[...,None]*ab).T)
def dC(bd,x0,x1):  # distancia del segmento [x0,x1] del eje x al borde de lo libre
    a,b=bd; ab=b-a; l2=np.maximum((ab**2).sum(1),1e-12)
    d=min(pseg(np.array([x0,0.]),a,ab,l2).min(),pseg(np.array([x1,0.]),a,ab,l2).min())
    dx=np.maximum(np.maximum(x0-a[:,0],a[:,0]-x1),0); d=min(d,np.hypot(dx,a[:,1]).min())
    s=a[:,1]*b[:,1]<0       # cruces del eje
    if s.any():
        xc=a[s,0]-a[s,1]*ab[s,0]/ab[s,1]
        if ((xc>=x0)&(xc<=x1)).any(): return 0.
    return d
def simula(s,dens,modo,par=0,fac=1.):
    P,V,r,g=escena(s,dens,fac); x=0.;v=0.;bd=None;tb=0.;sig=0.;nb=nc=fs=0
    for i in range(int(SEG/DT)):
        t=i*DT
        def cert(u):   # holgura si durante este paso va a u y luego frena
            nonlocal nc; nc+=1; ts=u/AC+DT
            return dC(bd,x,x+u*DT+u*u/(2*AC))-R-M-W*(t-tb+ts)
        quiere=min(v+AC*DT,VN); fresco=False
        toca=bd is None or modo=='siempre' or (modo=='fijo' and t-tb>=par*DT-1e-9) or (modo=='plazo' and t>=sig-1e-9)
        def mira():
            nonlocal bd,tb,nb,fresco; bd=barrido(P+V*t,r,x,g); tb=t; nb+=1; fresco=True
        if toca: mira()
        h=cert(quiere)
        if h<=0 and modo in('tarde','plazo') and not fresco: mira(); h=cert(quiere)
        u=quiere
        if h<=0:
            u=v
            if v==0 or cert(v)<=0: u=max(v-AC*DT,0.)
        elif modo=='plazo' and fresco:  # plazo prudente: la holgura baja como mucho v+w por segundo a velocidad nominal
            sig=t+DT*max(1,int(h/((VN+W)*DT))) if quiere==VN else t+DT
        if u>0 and h>0:  # verdad: holgura real frente a los objetos
            L=u*DT+u*u/(2*AC); q=P+V*t; dx=np.maximum(np.maximum(x-q[:,0],q[:,0]-x-L),0)
            fs+=(np.hypot(dx,q[:,1])-r).min()-R<W*(u/AC+DT)
        x+=u*DT; v=u
    return nb,x,int(fs),nc
def lote(ss,modo,par=0,fac=1.):
    return [np.sum([simula(s,d,modo,par,fac) for s in ss],0).round(2).tolist() for d in range(3)]
A={'columnas':['barridos','metros','sies_falsos','calculos_de_holgura'],'filas':'densidad baja, media, alta'}; out['A']=A
aj=range(4); base=lote(aj,'siempre'); A['ajuste_siempre']=base; per=[1]*3
A['ajuste_fijo']={}
for p in(2,4,6,10):
    f=lote(aj,'fijo',p); A['ajuste_fijo'][p]=f
    for d in range(3):
        if f[d][1]>=.99*base[d][1]: per[d]=p
A['periodo_fijo_elegido']=per; guarda(); print('ajuste',per,time.time()-t00,flush=True)
ex=range(100,108)
for n in('siempre','plazo','tarde'): A[n]=lote(ex,n); guarda(); print(n,A[n],time.time()-t00,flush=True)
A['fijo']=[np.sum([simula(s,d,'fijo',per[d]) for s in ex],0).round(2).tolist() for d in range(3)]
A['tarde_hipotesis_rota_x2']=lote(ex,'tarde',0,2.); A['siempre_hipotesis_rota_x2']=lote(ex,'siempre',0,2.)
out['seg_total']=time.time()-t00; guarda(); print(json.dumps(A,ensure_ascii=False))
