"""Spatial recovery on real synchronized temperature profiles. Integer scale is 0.001 degree C."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np,csv,io,itertools,json,sys
p=Path(__file__).parent;R=p/'resultados';R.mkdir(exist_ok=True)
zones=['T1','T2','T3','T4','T5','T7','T8','T9']
n=len(zones)
def build_input():
    from datos_reales import archive,sources
    sources['energy']=('374/appliances+energy+prediction','2fccf354445d886e7917620b0195db1f3e3e34d5a067a93b844694a4c561255a')
    archivefile=archive('energy')
    with io.TextIOWrapper(archivefile.open('energydata_complete.csv')) as f,open(p/'datos/temperaturas.csv','w',encoding='utf-8',newline='') as g:
        w=csv.writer(g);w.writerow(['date']+zones)
        for row in csv.DictReader(f):
            w.writerow([row['date']]+[int(round(1000*float(row[v]))) for v in zones])
def partitions(n):
    def go(t):
        if len(t)==n: yield t;return
        for c in range(2+max(t)):yield from go(t+(c,))
    yield from go((0,))
def eval_error(A,g,D,t,sample):
    # Profiles and estimates are exact integers in half-thousandths.
    a=np.asarray(A);group=np.array(g)
    U=sample[:,None,a]+D[None,:,a]
    L=sample[:,None,a]-D.T[None,:,a]
    upper=np.sort(U,axis=2)[:,:,t]
    lower=np.sort(L,axis=2)[:,:,-t-1]
    result=np.zeros_like(sample)
    for code in set(g):
        m=group==code
        result[:,m]=upper[:,m].max(1)[:,None]+lower[:,m].min(1)[:,None]
        # With one exact identified anchor the measurement is the answer, even outside the class.
        if t==0 and m.sum()==1 and int(m.argmax()) in A:result[:,m]=2*sample[:,m]
    return np.abs(result-2*sample)
def run():
    if '--preparar' in sys.argv:build_input()
    rows=list(csv.DictReader(open(p/'datos/temperaturas.csv',encoding='utf8')))
    X=np.array([[int(r[z]) for z in zones] for r in rows],dtype='i8')
    m=len(X)*4//5;Y=X[m:]
    D=(X[:m,:,None]-X[:m,None,:]).max(0)
    assert np.all(D[:,None,:]<=D[:,:,None]+D[None,:,:])
    slack=np.amax(Y[:,:,None]-Y[:,None,:]-D,axis=(1,2))
    assert np.min(slack)==0
    P=np.asarray(list(partitions(n)),dtype='i2');assert len(P)==4140
    # Fewer messages win ties between optimal codes for a fixed set of anchors.
    P=P[np.argsort(P.max(1),kind='stable')]
    eq=(P[:,:,None]==P[:,None,:])
    count=P.max(1)+1;limit={b:int((count<=2**b).sum()) for b in range(4)}
    out=[];front=[];lowerproof=[]
    for t in (0,1):
        for l in range(2*t+1,n+1):
            best=[None]*4
            for A in itertools.combinations(range(n),l):
                a=np.array(A)
                cost=D[:,a,None]+D[None,a,:]
                score=np.sort(cost,axis=1)[:,2*t,:]
                # Score is nonnegative on the diagonal. Negative entries need no clipping.
                E=(eq*score[None,:,:]).max(axis=(1,2))
                for b in range(4):
                    i=int(E[:limit[b]].argmin());v=int(E[i])
                    out.append([t,l,b,' '.join(zones[j] for j in A),v,*P[i]])
                    state=(v,int(count[i]),A,i)
                    if best[b] is None or state<best[b]:best[b]=state
            for b,(v,c,A,j) in enumerate(best):
                g=P[j].tolist()
                e=eval_error(A,g,D,t,Y)
                assert np.all(e<=v+2*slack[:,None]) and np.all(e[slack==0]<=v)
                X0=eval_error(A,g,D,t,X[:m]);assert np.max(X0)<=v
                r=dict(bad=t,sensors=l,bits=b,nmessages=c,worst=v/2000,anchor=[zones[j] for j in A],code=g,
                       holdout_mae=float(e.mean()/2000),holdout_max=float(e.max()/2000),
                       violations=int((e>v).sum()),bad_times=int((e>v).any(1).sum()),
                       holdout_valid_max=float(e[slack==0].max()/2000),train_max=float(X0.max()/2000))
                front.append(r)
    with open(R/'habitaciones_perfiles.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['bad','count','bits','anchors','width_millidegrees']+zones);w.writerows(out)
    info=dict(zones=zones,N=len(X),train=m,test=len(Y),first=rows[0]['date'],cut=rows[m]['date'],last=rows[-1]['date'],
       D=D.tolist(),envelope_ok=int((slack==0).sum()),envelope_exceeded=int((slack>0).sum()),max_slack=float(slack.max()/1000),front=front)
    (R/'habitaciones.json').write_text(json.dumps(info,indent=2))
    print(info['cut'],info['envelope_ok'],info['envelope_exceeded'],info['max_slack'])
    for r in front:
        if r['bits']==0:print()
        print(r['sensors'],r['bits'],r['worst'],round(r['holdout_mae'],3),r['holdout_max'],r['bad_times'],end=' | ')
    print()
if __name__=='__main__':run()
