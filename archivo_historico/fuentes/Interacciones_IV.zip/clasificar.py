"""Paired, frozen network comparison. Uses the same eight fits and split as the earlier study."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np, csv,json, warnings
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
from scipy.special import softmax,log_softmax
from scipy.stats import beta,binomtest
p=Path(__file__).parent;R=p/'resultados';R.mkdir(exist_ok=True)
def load():
    X,y=load_digits(return_X_y=True)
    X=(X.astype(np.float32)-8)/8
    b=np.load(p/'datos/indices_digitos.npz')
    tr,ca,te=b['entrenar'],b['calibrar'],b['prueba']
    assert np.array_equal(np.sort(np.r_[tr,ca,te]),np.arange(len(y)))
    return X,y,tr,ca,te
def fit(X,y,seed):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',ConvergenceWarning)
        model=MLPClassifier(hidden_layer_sizes=(128,128),activation='relu',solver='adam',batch_size=96,learning_rate_init=.002,random_state=140+seed,max_iter=55,tol=0,n_iter_no_change=100)
        model.fit(X,y)
    return [(w.copy(),b.copy()) for w,b in zip(model.coefs_,model.intercepts_)]
def predict(X,net):
    for j,(w,b) in enumerate(net):
        X=X@w+b
        if j<len(net)-1:np.maximum(X,0,out=X)
    return X
def compact(net,m,u):
    w,b=net[0];return [(w[m].copy(),(b+u[~m]@w[~m]).copy())]+net[1:]
def old99():
    with open(p/'datos/selecciones_41.csv',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    M=np.zeros((len(rows),64),bool)
    for i,r in enumerate(rows):M[i,np.array(list(map(int,r['indices_desde_uno'].split(','))))-1]=1
    assert len(M)==99 and M.all(0).sum()==32
    return M,np.array([float(r['train']) for r in rows])
def logits(X,u,net,M):
    for j in range(0,len(M),16):
        Y=np.where(M[j:j+16,None],X[None],u)
        yield predict(Y.reshape(-1,64),net).reshape(len(Y),len(X),10)
def divergence(X,net,u,ref,M):
    tgt=softmax(ref.astype('d'),axis=1)
    return np.concatenate([-(log_softmax(v.astype('d'),axis=2)*tgt[None]).sum(2).mean(1) for v in logits(X,u,net,M)])
def greedy(X,u,net,minimum=16):
    ref=predict(X,net);m=np.ones(64,bool);path={64:m.copy()};calls=0
    while m.sum()>minimum:
        choices=np.repeat(m[None],m.sum(),axis=0)
        choices[np.arange(len(choices)),np.where(m)[0]]=False
        loss=divergence(X,net,u,ref,choices);calls+=len(choices)
        m=choices[int(np.argmin(loss))];path[int(m.sum())]=m.copy()
    return path,calls
def metric(z,ref,y):
    i=ref.argmax(1);j=z.argmax(1);bad=(i!=j).sum()
    new=int(((i!=y)&(j==y)).sum());lost=int(((j!=y)&(i==y)).sum())
    return {'correct':int((j==y).sum()),'agree':int((i==j).sum()),'gained':new,'lost':lost,
         'wrong_change':int(bad-new-lost),'p_pair':binomtest(new,new+lost).pvalue if new+lost else 1.,
         'disagree_upper95_iid':float(beta.ppf(.95,bad+1,len(i)-bad)) if bad<len(i) else 1.,
         'nll':float(-log_softmax(z.astype('d'),axis=1)[np.arange(len(i)),y].mean())}
def write(name,rows):
    with open(R/(name+'.csv'),'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def run():
    X,y,tr,ca,te=load();M,ret=old99()
    u=X[tr].mean(0);Var=np.var(X[tr],axis=0)
    var=np.zeros(64,bool);var[np.argsort(-Var,kind='stable')[:41]]=True
    rng=np.random.default_rng(5911)
    random=np.stack([np.isin(np.arange(64),rng.choice(64,41,replace=False)) for _ in range(99)])
    C=np.cov(X[tr],rowvar=False)**2;C/=C.sum()
    cov=lambda m:float(C[np.ix_(m,m)].sum())
    assert max(abs(cov(m)-z) for m,z in zip(M,ret))<1e-12
    rows=[];more=[];detail=[];pruning=[];examples=[]
    for seed in range(8):
        net=fit(X[tr],y[tr],seed)
        ref=predict(X[ca],net)
        path,calls=greedy(X[ca],u,net)
        best=int(divergence(X[ca],net,u,ref,M).argmin())
        selections={'full':np.ones(64,bool),'mandatory32':M.all(0),'maxcov':M[ret.argmax()],'var41':var,'cal99':M[best]}
        for k in [56,48,41,40,36,32,28,24,20,16]:selections['kl'+str(k)]=path[k]
        assert calls==sum(range(17,65)) and np.array_equal(M[ret.argmax()],M[0])
        refte=predict(X[te],net)
        for tag,m in selections.items():
            short=compact(net,m,u)
            z=predict(X[te][:,m],short)
            expected=predict(np.where(m,X[te],u),net)
            assert np.array_equal(z.argmax(1),expected.argmax(1))
            pars=sum(w.size+b.size for w,b in short)
            rows.append(dict(seed=seed,method=tag,k=int(m.sum()),parameters=pars,covariance=cov(m),
                **metric(z,refte,y[te]),pixels=' '.join(map(str,np.where(m)[0]+1))))
            if seed==0:
                for t,id in enumerate(te):
                    detail.append(dict(method=tag,idx=int(id),label=int(y[id]),full=int(refte[t].argmax()),prediction=int(z[t].argmax())))
                if tag in ['full','kl41','maxcov']:
                    np.savez_compressed(R/('red_'+tag+'.npz'),mask=m,mean=u,**{('w%d'%j):w for j,(w,b) in enumerate(short)},**{('b%d'%j):b for j,(w,b) in enumerate(short)})
        for tag,F in [('cov99',M),('random99',random)]:
            for j,z in enumerate(np.concatenate(list(logits(X[te],u,net,F)))):
                more.append(dict(seed=seed,family=tag,index=j,cov=cov(F[j]),**metric(z,refte,y[te])))
        # Secondary comparison with new models fitted on retained coordinates.
        for tag in ['maxcov','kl41','var41']:
            m=selections[tag]
            model=fit(X[tr][:,m],y[tr],seed)
            z=predict(X[te][:,m],model)
            rows.append(dict(seed=seed,method=tag+'_refit',k=int(m.sum()),parameters=sum(w.size+b.size for w,b in model),
                 covariance=cov(m),**metric(z,refte,y[te]),pixels=' '.join(map(str,np.where(m)[0]+1))))
        print('Seed',seed,[(r['method'],r['correct'],r['agree']) for r in rows if r['seed']==seed and r['method'] in ('full','maxcov','var41','kl41','cal99','kl32','mandatory32','maxcov_refit','kl41_refit')],flush=True)
    write('clasificacion',rows);write('comparaciones',more);write('predicciones',detail)
    summary={}
    for tag in list(dict.fromkeys(r['method'] for r in rows)):
        select=[r for r in rows if r['method']==tag]
        summary[tag]={name:np.mean([r[name] for r in select]) for name in ['correct','agree','covariance','gained','lost','parameters','nll']}
    for tag in ['cov99','random99']:
        select=[r for r in more if r['family']==tag]
        summary[tag]={name:np.mean([r[name] for r in select]) for name in ['correct','agree','cov','gained','lost','nll']}
    (R/'resumen_redes.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':run()
