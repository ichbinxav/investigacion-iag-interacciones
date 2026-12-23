"""Rival ric con mas memoria visible: contadores por accion (que base.Datos ya guarda y ric no usa) y ultima vez que se uso la misma accion."""
import sys,json,glob,pickle,time,collections as C; Q=sys.argv[1]
sys.path[:0]=[Q+'/examen',Q+'/rivales',Q+'/piezas',Q+'/comun']
import warnings; warnings.filterwarnings('ignore')
import numpy as np
from base import *; import clasicos as cl; from clasicos import *; from correr import examina
from sklearn.ensemble import ExtraTreesClassifier
class D2(Datos):
    def __init__(s): s.g=[]; super().__init__()
    def corta(s,x=None): super().corta(x); s.l1=[-1]*A; s.l2=[-1]*A
    def mete(s,x,a,y):
        s.g.append((s.l1[a],s.l2[a])); super().mete(x,a,y); s.l1[a]=idx(x); s.l2[a]=idx(y)
    def ext(s,a): return np.array([u for f,u in zip(s.f,s.g) if f[3]==a],np.int64).reshape(-1,2)
def fe(si,prev,pa,t,cta,l1,l2,i,nivel):
    X=[rasgos(si,prev,pa,t,True)]
    if nivel>=1: X+=[cta,cta%2,cta%3]
    if nivel>=2:
        n=(l1<0)[:,None]; X+=[np.where(n,-1,S[np.maximum(l1,0)]),np.where(n[:,0],-1,S[np.maximum(l2,0),i])[:,None]]
        X+=[np.where(n,-1,(LEY1[si]+S[np.maximum(l2,0),i][:,None]-LEY1[np.maximum(l1,0)])%K)]
    return np.concatenate(X,1).astype(np.float32)
class RP(Clasico):
    def __init__(self,semilla=0,nivel=0,wp=.5,**o): super().__init__(semilla,modelo='mixto',pasado=True,rico=True); self.nivel,self.wp=nivel,wp
    def nuevo_mundo(self,info): super().nuevo_mundo(info); self.D=D2()
    def ajusta(self):
        if self.nivel==0 and self.wp==.5: self.pasado=True; return super().ajusta()
        self.pasado=False; super().ajusta(); self.B={}
        for (a,i),r in self.R.items():
            w=1/(1+math.exp(min(max(r,-50),50))); F=self.D.de(a)
            if w<1-1e-3 and len(F)>8:
                U=self.D.ext(a); X=fe(F[:,2],F[:,5],F[:,6],F[:,1],F[:,7:],U[:,0],U[:,1],i,self.nivel); y=S[F[:,4],i]
                self.B[a,i]=(1-w,ExtraTreesClassifier(40,max_features=.3,random_state=self.sem,n_jobs=1).fit(X,y))
    def ahora(self,s,a,i):
        if self.nivel==0 and self.wp==.5: return super().ahora(s,a,i)
        p=self.P[a][i][0][idx(s)]
        if (a,i) in self.B:
            w,b=self.B[a,i]; D=self.D; g=lambda x: np.array([x]); X=fe(g(idx(s)),g(D.prev),g(D.pa),g(D.t),np.array([D.cta]),g(D.l1[a]),g(D.l2[a]),i,self.nivel); z=np.zeros(K); z[b.classes_]=b.predict_proba(X)[0]
            p=(1-w)*p+w*((1-self.wp)*p+self.wp*z)
        return p
if __name__=='__main__':
    fams=sys.argv[2].split(','); nivel=int(sys.argv[3]); wp=float(sys.argv[4]); par,tot=int(sys.argv[5]),int(sys.argv[6]); W={}; t0=time.time()
    for p in sorted(glob.glob(Q+'/mundos_*.pkl')): W.update(pickle.load(open(p,'rb')))
    L=[(v,k,it) for v in sorted(W) for k,it in enumerate(W[v]) if it['tipo'] in fams]; sal=f"{Q}/rp_{nivel}_{wp}.jsonl"
    import os; ya={tuple(json.loads(l)[:2]) for l in open(sal)} if os.path.exists(sal) else set()
    for n,(v,k,it) in enumerate(L):
        if n%tot!=par or (v,k) in ya: continue
        if time.time()-t0>48: print('sigue'); break
        f=examina(RP(semilla=v,nivel=nivel,wp=wp),it,(v,k),300)
        open(sal,'a').write(json.dumps([v,k,f['tipo'],sum(t[1] for t in f['tareas']),f['pred_ajena'],f['cpu']])+'\n')
