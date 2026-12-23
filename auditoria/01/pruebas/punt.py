"""Alarma original frente a alarma con 'fallo raro' (tasa extra q pequena, comun el ruido). Calibra en la 1a mitad de vidas de catalogo, mide en la 2a."""
import json,sys,math,numpy as np
T=sys.argv[1]; K=5; NL=355; EPS=np.array([0,.05,.1,.15]); QE=np.minimum(1-EPS*(K-1)/K,1-1e-4); LQ,LF=np.log(QE),np.log((1-QE)/(K-1)); LN=math.log(NL)
def lse(x,ax=None):
    m=np.max(x,axis=ax,keepdims=True); r=m+np.log(np.exp(x-m).sum(axis=ax,keepdims=True)); return float(r.squeeze()) if ax is None else np.squeeze(r,axis=ax)
Qx=np.array([.02,.03,.05,.08,.12])
def punt(W):
    M0=[];M1=[]
    for a,i,n,k,_ in W['o']:
        k=np.array(k); M0.append(lse(k[:,None]*LQ+(n-k)[:,None]*LF,0)-LN)
        p=QE[None]*(1-Qx[:,None]); M1.append(lse(np.stack([kk*np.log(p)+(n-kk)*np.log((1-p)/(K-1)) for kk in k]).reshape(-1,4),0)-LN-math.log(len(Qx)))
    M0,M1=np.array(M0),np.array(M1); s=M0.sum(0); r=[lse(s-M0[t]+M1[t])-lse(s) for t in range(len(M0))]; j=int(np.argmax(r)); return r[j],W['o'][j][0]
rd=lambda f:[json.loads(l) for l in open(f'{T}/{f}.jsonl')]
cat=rd('cat'); h=len(cat)//2; ca=[punt(w)[0] for v in cat[:h] for w in v['W']]; te=[w for v in cat[h:] for w in v['W']]; ra=[w for v in rd('raras') for w in v['W']]
pc=np.array([punt(w)[0] for w in te]); pr=[punt(w) for w in ra]; b=np.array([x[0] for x in pr]); ac=np.array([x[1] in w['aj'] for x,w in zip(pr,ra)])
orig=lambda W:max(x[4] for x in W['o'])
o=np.array([orig(w) for w in ra]); oc=np.array([orig(w) for w in te]); eps=np.array([w['eps'] for w in ra])
print('calibracion',len(ca),'prueba catalogo',len(te),'raras',len(ra))
print('ORIGINAL umbral 3: raras %d (%.1f%%), falsas %d'%((o>3).sum(),100*(o>3).mean(),(oc>3).sum()))
for al in (.01,.003):
    u=np.quantile(ca,1-al); a=b>u
    print('NUEVA cal %.3f umbral %.2f: raras %d (%.1f%%), accion correcta %d, falsas en prueba %d de %d; original O nueva: raras %d falsas %d'%(al,u,a.sum(),100*a.mean(),(a&ac).sum(),(pc>u).sum(),len(pc),(a|(o>3)).sum(),((pc>u)|(oc>3)).sum()),'por ruido',{e:'%d/%d'%((a&(eps==e)).sum(),(eps==e).sum()) for e in (0,.05,.1,.15)})
    uo=np.quantile([orig(w) for v in cat[:h] for w in v['W']],1-al); print('   original recalibrada umbral %.2f: raras %d falsas %d'%(uo,(o>uo).sum(),(oc>uo).sum()))
# techo: cuantas observaciones por accion hacen falta con ruido conocido para detectar tasa extra q (falsa .01/6 por accion, potencia .8), binomial exacta
from scipy.stats import binom
for q in (.02,.05,.085):
    r=[]
    for e in (0,.05,.1,.15):
        p0=max(e*.8,1e-4); p1=p0+(1-p0)*q; n=20
        while True:
            c=binom.isf(.01/6,n,p0); 
            if binom.sf(c,n,p1)>=.8: break
            n=int(n*1.03)+1
        r.append(n)
    print('q',q,'observaciones por accion con ruido 0,5,10,15%:',r)
