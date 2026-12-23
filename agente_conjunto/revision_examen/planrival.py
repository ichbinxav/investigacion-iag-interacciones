"""El agente con el mismo modelo pero planificando como ric: primer paso con el contexto real, los siguientes sin contexto."""
import sys,json,glob,pickle,time,os; Q=sys.argv[1]
sys.path[:0]=[Q+'/examen',Q+'/agente',Q+'/rivales',Q+'/piezas',Q+'/comun']
import warnings; warnings.filterwarnings('ignore')
import numpy as np
from conjunto import *; from correr import examina
class CP(Conjunto):
    def _planea(self):
        P={a:{} for a in range(A)}
        for (a,i),o in self.O.items():
            q=(1-o.wh)*o.Pc[None].astype(np.float32)
            for h in o.hips:
                w=h.w*o.wh
                if w>=.005: q=q+w*(h.P if h.ctx is None else h.P.mean(0)[None])
            if o.res:
                w=o.peso; q=q*w[0]
                for z in (1,2):
                    if z in o.res: q=q+w[z]*o.res[z][None].astype(np.float32)
                if 3 in o.res: q=q+w[3]*o.res[4][None].astype(np.float32)
            P[a][i]=q/q.sum(-1,keepdims=True)
        self.ks=[]; self.plan=Plan(P,self.eps,1,None)
    def actua(self,s,obj,quedan):
        if self.plan is None: self._planea()
        V=self.plan.valores(obj,quedan)[quedan-1][0]; q=np.zeros(A); si=idx(s); F=self.D.cruda(si)
        for a in range(A):
            w=np.ones(1); n=np.array([si]); pr={i:self.ahora(si,a,i,F) for (b,i) in self.O if b==a}; vs=sorted(pr,key=lambda i:float(pr[i].max()))[:3]
            for i in pr:
                if i not in vs: n=n+(int(pr[i].argmax())-s[i])*POT[i]
            for i in vs:
                p=(1-self.eps)*pr[i]+self.eps/K; w=np.outer(w,p).ravel(); n=(n[:,None]+(np.arange(K)-s[i])*POT[i]).ravel()
            q[a]=w@V[n]
        m=np.flatnonzero(q>=q.max()-1e-9); return int(self.r.choice(m))
if __name__=='__main__':
    fams=sys.argv[2].split(','); par=int(sys.argv[5]); W={}; t0=time.time(); sal=f'{Q}/rp_agente_planrival.jsonl'
    for p in sorted(glob.glob(Q+'/mundos_*.pkl')): W.update(pickle.load(open(p,'rb')))
    L=[(v,k,it) for v in sorted(W) for k,it in enumerate(W[v]) if it['tipo'] in fams]; ya={tuple(json.loads(l)[:2]) for l in open(sal)} if os.path.exists(sal) else set()
    for n,(v,k,it) in enumerate(L):
        if n%2!=par or (v,k) in ya: continue
        if time.time()-t0>42: print('sigue'); break
        f=examina(CP(semilla=v),it,(v,k),300); open(sal,'a').write(json.dumps([v,k,f['tipo'],sum(t[1] for t in f['tareas']),f['pred_ajena'],f['cpu']])+'\n')
