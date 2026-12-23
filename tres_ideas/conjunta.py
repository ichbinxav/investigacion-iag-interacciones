"""Eleccion de filas a 8 bits: individual (regla WL27), individual libre y conjunta convexa (Frank-Wolfe) con cota inferior certificada."""
import sys,time,json,numpy as np,torch
torch.set_num_threads(4); D=torch.float64
def prep(Z,t): c,o,h=(torch.from_numpy(Z[k][t]).to(D) for k in('q4','orig','q8')); return c,h-c,torch.log_softmax(o,1)
def kl(c,d,lp,x): z=c+d*x; p=lp.exp(); return float((p*(lp-torch.log_softmax(z,1))).sum(1).mean())
def grad(c,d,lp,x): return ((torch.softmax(c+d*x,1)-lp.exp())*d).mean(0)
def top(s,K): x=torch.zeros_like(s); x[torch.topk(s,K).indices]=1; return x
def indiv(c,d,lp,K,bloque=0):
    p=lp.exp(); o=torch.from_numpy(Z['orig'][t_]).to(D); e4=c-o; e8=c+d-o; g=(p*(1-p)*(e4**2-e8**2)).mean(0)
    if not bloque: return top(g,K)
    r=torch.argsort(torch.argsort(-g.view(-1,64),1),1); return (r<bloque).view(-1).to(D)
def fw(c,d,lp,x,K,it=400,tol=2e-4,seg=40):
    lb=-1e9; t0=time.time(); X=x.clone(); f=kl(c,d,lp,X); bx,bf=x.clone(),f
    for k in range(it):
        g=grad(c,d,lp,X); s=top(-g,K); lb=max(lb,f-float((g*(X-s)).sum()))
        fs=kl(c,d,lp,s)
        if fs<bf: bx,bf=s.clone(),fs
        a,b=0.,1.
        for _ in range(12):
            m1,m2=a+(b-a)/3,b-(b-a)/3
            if kl(c,d,lp,X+m1*(s-X))<kl(c,d,lp,X+m2*(s-X)): b=m2
            else: a=m1
        X=X+(a+b)/2*(s-X); f=kl(c,d,lp,X)
        if k%5==4:
            r=top(X-1e-9*grad(c,d,lp,X),K); fr=kl(c,d,lp,r)
            if fr<bf: bx,bf=r,fr
        if bf-lb<tol*max(bf,1e-9) or time.time()-t0>seg: break
    return bx,bf,lb,f,k+1
if __name__=='__main__':
    Z=np.load(sys.argv[1]); Z={k:Z[k] for k in Z.files}; tok=np.load(sys.argv[2]); y=tok[:,1:].ravel(); K=47520; W=np.arange(240)//24
    parts=[('4 ventanas como WL27',[np.arange(4)],[np.arange(4,10)])]+[('10 ventanas en 5 pliegues',[np.setdiff1d(np.arange(10),[2*i,2*i+1]) for i in range(5)],[np.array([2*i,2*i+1]) for i in range(5)])]
    out={}
    for name,cal,te in parts:
        R={}; info=[]
        for C,E in zip(cal,te):
            t_=np.isin(W,C); e_=np.isin(W,E); c,d,lp=prep(Z,t_); A={'wl27':indiv(c,d,lp,K,20),'individual libre':indiv(c,d,lp,K)}
            bx,bf,lb,fr,n=fw(c,d,lp,A['individual libre'],K,seg=float(sys.argv[3])); A['conjunta']=bx; o=torch.ones(152064,dtype=D); A['4 bits']=0*o; A['8 bits']=o
            info.append(dict(cota=lb,conjunta=bf,relajada=fr,iter=n,**{k:kl(c,d,lp,A[k]) for k in('wl27','individual libre','4 bits','8 bits')}))
            c,d,lp=prep(Z,e_); yy=torch.from_numpy(y[e_].astype('i8'))
            for k,x in A.items(): l=torch.log_softmax(c+d*x,1); R.setdefault(k,[]).append(((lp.exp()*(lp-l)).sum(1).view(-1,24).mean(1).numpy(),(-l.gather(1,yy[:,None])[:,0]).view(-1,24).mean(1).numpy()))
            R.setdefault('original',[]).append((np.zeros(len(E)),(-lp.gather(1,yy[:,None])[:,0]).view(-1,24).mean(1).numpy()))
        print('\n##',name); print(' calibracion: cota %.5f conjunta %.5f individual %.5f wl27 %.5f | 4 bits %.5f 8 bits %.6f | iter %s'%(*[np.mean([i[k] for i in info]) for k in('cota','conjunta','individual libre','wl27','4 bits','8 bits')],[i['iter'] for i in info]))
        base=np.concatenate([a[1] for a in R['original']])
        for k in('8 bits','conjunta','individual libre','wl27','4 bits'):
            q=np.concatenate([a[0] for a in R[k]]); n=np.concatenate([a[1] for a in R[k]]); print('  fuera %-17s KL %.5f  PPL %+.2f%%  ventanas mejor que wl27 (KL) %d/%d'%(k,q.mean(),100*(np.exp((n-base).mean())-1),(q<np.concatenate([a[0] for a in R['wl27']])).sum(),len(q)))
        out[name]=info
    json.dump(out,open(sys.argv[1].replace('logits.npz','conjunta.json'),'w'))
