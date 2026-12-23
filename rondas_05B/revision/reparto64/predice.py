import json,numpy as np
B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/'
C=json.load(open(B+'rondas_05B/controles.json'));M=C['medidas'];J=json.load(open(B+'rondas_05B/mps/plan.json'));g={k:v for k,v in J['grupos'].items() if k!='embed'}
z=np.load(B+'rondas_05B/mps/escalas.npz');R={n:np.array([t[1] for t in v]) for n,v in J['plan'].items()};b0={n:np.array([t[2] for t in v]) for n,v in J['plan'].items()};nc={n:len(z[n]) for n in R}
par=lambda n:int(R[n].sum())*nc[n]
G=sorted(g);S=np.array([sum(par(n) for n in g[k]) for k in G]);print('unidades',S.sum(),357826560,'atencion',S[[k.endswith('attn') for k in G]].sum()/S.sum())
m=np.array([sum((R[n]*nc[n]*b0[n]).sum() for n in g[k]) for k in G])/S
up=np.array([M[k+' +1'][0] for k in G]);se=np.array([M[k+' +1'][1] for k in G]);dn=np.array([M[k+' -1'][0] if k+' -1' in M else np.nan for k in G])
at=np.array([k.endswith('attn') for k in G])
print('+1: suma',up.sum(),'ee mediano',np.median(se),'z mediano',np.median(-up/se),'| -1/+1 mediana',np.nanmedian(-dn/up),'media bits atn/mlp',m[at].mean(),m[~at].mean())
D0=np.maximum(-up,0)*4/3; D3=D0*3.75**(m-3); print('dano a 3 uniforme implicito codec viejo',D3.sum()); 
units=S//114688
def mochila(D,niv,obj,cap):  # D: dict nivel->vector dano
    f=np.full(cap+1,np.inf);f[0]=0;el=[]
    for i in range(len(S)):
        h=np.full((len(niv),cap+1),np.inf)
        for j,b in enumerate(niv):
            q=units[i]*(b-niv[0])
            if q<=cap:h[j,q:]=f[:cap+1-q]+D[b][i]
        el.append(h.argmin(0));f=h.min(0)
    r=int(np.argmin(f));v=f[r];b=np.zeros(len(S),int)
    for i in range(len(S)-1,-1,-1):j=el[i][r];b[i]=niv[j];r-=units[i]*(niv[j]-niv[0])
    return b,v
E3=.0708;E4=.0174;U=units.sum()
for r2 in (3.7,4.8):
  for base,niv,T in ((3,(2,3,4),E3),(4,(2,3,4,5),E4),(4,(2,3,4),E4)):
    s=D3/D3.sum()*E3;lv={2:s*r2,3:s,4:s/4.07,5:s/4.07/3.75}
    ref=lv[base].sum();cap=int(U*(base-2))
    b,v=mochila(lv,niv,0,cap);assert (units*b).sum()<=U*base
    # regla de papel: atencion +1, mlp de menor dano por byte -1
    p=np.full(len(S),base);p[at]=base+1 if base+1 in lv else base;o=[i for i in np.argsort(lv[base]) if not at[i]]
    if base+1 in niv or base==3:
      k=0
      while (units*p).sum()>U*base:p[o[k]]=base-1;k+=1
      vr=sum(lv[p[i]][i] for i in range(len(S)))
      # papel ciego: bajan los mlp sin saber cuales (media)
      prom=lv[base+1][at].sum()+lv[base][~at].sum()+k*(lv[base-1]-lv[base])[~at].mean()
    else:vr=prom=np.nan;k=0
    # barajado: mismo histograma por tipo
    rng=np.random.default_rng(0);sh=[]
    for _ in range(2000):
      q=b.copy();q[at]=rng.permutation(q[at]);q[~at]=rng.permutation(q[~at]);sh.append(sum(lv[q[i]][i] for i in range(len(S))))
    f=lambda x:round(100*np.expm1(x-ref),2)
    print('r2',r2,'base',base,'niveles',niv,'| dano uniforme %.4f'%ref,'optimo %.4f PPL %+.2f%%'%(v,f(v)),'atencion bits %.2f mlp %.2f'%(b[at].mean(),b[~at].mean()),{int(t):int((b==t).sum()) for t in niv},'| papel+mejores mlp',f(vr),'baja',k,'papel ciego',f(prom),'barajado media',f(np.mean(sh)),'[%.2f %.2f]'%tuple(f(x) for x in np.percentile(sh,[5,95])))
print('dano por bit-unidad atn/mlp',np.median((D3/units)[at]),np.median((D3/units)[~at]))
# ruido: mochila con ruido de sondas
s=D3/D3.sum()*E3
for fac in (.25,.5,1.):
  gan=[];rng=np.random.default_rng(1)
  for _ in range(30):
    x=np.maximum(s*(1+fac*rng.normal(size=len(s))),1e-5);b,_=mochila({2:x*4.25,3:x,4:x/4.07},(2,3,4),0,int(U));t={2:s*4.25,3:s,4:s/4.07};gan.append(100*np.expm1(sum(t[b[i]][i] for i in range(len(S)))-s.sum()))
  print('ruido relativo',fac,'ganancia media %.2f%%'%np.mean(gan))
