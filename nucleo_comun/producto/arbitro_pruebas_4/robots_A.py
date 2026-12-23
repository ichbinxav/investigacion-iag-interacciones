import numpy as np, json, sys, time
t00=time.time(); out={}
def guarda(): json.dump(out,open('resultados.json','w'),indent=1,ensure_ascii=False)
R=0.3; T=10.0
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
A={}; per=[6,6,4]; ex=range(100,104); out['A']=A
import warnings; warnings.filterwarnings('ignore')
A['fijo']=[np.sum([simula(s,d,'fijo',per[d]) for s in ex],0).round(2).tolist() for d in range(3)]; print('fijo',A['fijo'],time.time()-t00,flush=True)
for n in('tarde','plazo','siempre'): A[n]=lote(ex,n); print(n,A[n],time.time()-t00,flush=True)
A['tarde_x2']=lote(ex,'tarde',0,2.); print('tarde_x2',A['tarde_x2'],time.time()-t00,flush=True)
