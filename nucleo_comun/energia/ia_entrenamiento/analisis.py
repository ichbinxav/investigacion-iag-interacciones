import numpy as np, json
from scipy.stats import beta
Z=np.load('curvas.npz'); EP=[1,3,9,27]; EV=128/192/3; C=18
def corre(v,t,regla):
    "regla(j, notas, vivos)->vivos; j=0,1,2. Coste en épocas."
    viv=np.arange(C); c=0; ant=0
    for j in range(4):
        n=regla(j-1,v[j-1,viv],viv) if j else viv
        viv=n; 
        c+=len(viv)*(EP[j]-ant); ant=EP[j]
        if USA[j]: c+=len(viv)*EV
    return viv[v[3,viv].argmax()],c
def fijo(ks):
    def g(j,n,viv): return viv[np.argsort(-n,kind='stable')[:ks[j]]]
    g.usa=[ks[0]<C,ks[1]<ks[0],ks[2]<ks[1],True]; return g
def margen(ms):
    def g(j,n,viv): return viv[n>=n.max()-ms[j]]
    g.usa=[m<9 for m in ms]+[True]; return g
B={}
for k in (1,2,3,4,6,9): B[f'1 época, quedan {k}']=fijo((k,k,k)); B[f'3 épocas, quedan {k}']=fijo((C,k,k))
for h in (2,3,4):
    a=[max(1,int(np.ceil(C/h**i))) for i in (1,2,3)]; B[f'sucesiva factor {h}']=fijo(a); B[f'sucesiva factor {h} desde época 3']=fijo((C,a[0],a[1]))
A={}
for m in (.02,.04,.07,.1,.15,.2):
    A[f'margen {m} igual']=margen((m,)*3); A[f'margen {m} decreciente']=margen((m,m/2,m/4)); A[f'margen {m} desde época 3']=margen((9,m,m/2))
ref=lambda j,n,viv:viv
ref.usa=[False]*3+[True]
def mide(r,v,t):
    global USA; USA=r.usa; f=[];c=[]
    for a,b in zip(v,t):
        i,q=corre(a,b,r); f.append(b[a[3].argmax()]-b[i]); c.append(q)
    return np.array(f),np.array(c)
cp=lambda k,n,d:1. if k==n else beta.ppf(1-d,k+1,n-k)
v,t=Z['val0'],Z['test0']; n=len(v)//2; R0=C*(27+EV); sal={'n_ajuste':n,'n_examen':len(v)-n,'n_sint':len(Z['val1']),'ref_epocas':R0}
def elige(F):
    o=[]
    for k,r in F.items():
        f,c=mide(r,v[:n],t[:n]); x=int((f>.02+1e-9).sum()); o.append((c.mean()/R0,k,x,cp(x,n,.05/len(F))))
    s=sorted(o); b=[x for x in s if x[3]<=.10]; return s,(b[0] if b else None)
def examen(r,vv,tt):
    f,c=mide(r,vv,tt); x=int((f>.02+1e-9).sum()); return dict(coste=round(float(c.mean()/R0),4),fallos=x,n=len(vv),fallo_sup95=round(float(cp(x,len(vv),.05)),4),perdida_media_pts=round(float(100*f.mean()),3),peor_pts=round(float(100*f.max()),2)),c
for nom,F in (('A',A),('B',B)):
    s,b=elige(F); sal[nom]={'tabla_ajuste':[(round(x[0],3),x[1],x[2],round(float(x[3]),3)) for x in s],'elegida':b and b[1]}
    if b:
        sal[nom]['examen'],c=examen(F[b[1]],v[n:],t[n:]); sal[nom]['sintetico'],_=examen(F[b[1]],Z['val1'],Z['test1']); sal[nom]['_c']=c
if all('_c' in sal[x] for x in 'AB'):
    a,b=sal['A'].pop('_c'),sal['B'].pop('_c'); r=np.random.default_rng(0); I=r.integers(0,len(a),(2000,len(a)))
    sal['A/B']=[round(float(a.mean()/b.mean()),4)]+[round(float(q),4) for q in np.quantile(a[I].mean(1)/b[I].mean(1),[.025,.975])]
for x in 'AB': sal[x].pop('_c',None)
sal['habituales_en_examen']={k:examen(B[k],v[n:],t[n:])[0] for k in ('1 época, quedan 1','1 época, quedan 3','sucesiva factor 3','sucesiva factor 2')}
# menos configuraciones, todas enteras (las q primeras son al azar)
az={}
for q in (2,3,6,9):
    f=[b[a[3].argmax()]-b[:q][a[3,:q].argmax()] for a,b in zip(v[n:],t[n:])]; az[q]=dict(coste=round(q/C,3),fallos=int((np.array(f)>.02+1e-9).sum()),perdida=round(100*float(np.mean(f)),2))
sal['azar']=az
json.dump(sal,open('resultados.json','w'),ensure_ascii=False,indent=1); print(json.dumps(sal,ensure_ascii=False))
