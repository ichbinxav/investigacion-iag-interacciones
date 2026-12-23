import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
import csv,json,tempfile,subprocess
from pathlib import Path
import numpy as np
p=Path(__file__).parent.resolve();R=p/'resultados'
def main():
    data=np.load(p/'datos/digitos.npz');x,y=data['X'],data['y']
    ids=np.load(p/'datos/indices_digitos.npz');tr,te=ids['entrenar'],ids['prueba']
    trees=json.loads((R/'bosque.json').read_text())
    # Only the calibration path masses enter the two learned orderings.
    raw=list(csv.DictReader(open(R/'cal_learned.csv')))
    M=np.array([[int(r['mask'])>>i&1 for i in range(64)] for r in raw],dtype=np.int64)
    w=np.array([int(r['count']) for r in raw],dtype=np.int64)
    I=np.argsort(-(w@M),kind='stable')
    live=w.copy();order=[]
    for step in range(64):
        losses=live@M;losses[order]=w.sum()+1
        i=int(losses.argmin());order.append(i)
        live*=1-M[:,i]
    policy=[np.random.default_rng(86420).permutation(64),np.argsort(-x[tr].var(0),kind='stable'),I,np.array(order[::-1])]
    assert all(len(set(A))==64 for A in policy)
    (R/'ordenes.json').write_text(json.dumps({tag:[int(i)+1 for i in m] for m,tag in zip(policy,['random','variance','incidence','backward'])},indent=2))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'data'
        with open(path,'w') as f:
            print(len(trees),file=f)
            for t in trees:
                print(len(t),file=f)
                for a in t:print(*a,file=f)
            for ord in policy:print(*ord,file=f)
            print(len(te),file=f)
            for i in te:print(i,y[i],*x[i],file=f)
        subprocess.run(['g++','-std=c++17','-O3','-march=native',str(p/'inferir.cpp'),'-o',str(Path(d)/'infer')],check=True)
        subprocess.run([str(Path(d)/'infer'),str(path),str(R/'votos.csv'),str(R/'tiempos.csv')],check=True)
        subprocess.run(['g++','-std=c++17','-O3','-march=native',str(p/'rapido.cpp'),'-o',str(Path(d)/'fast')],check=True)
        subprocess.run([str(Path(d)/'fast'),str(path),str(R/'votos_rapido.csv'),str(R/'cpu.csv')],check=True)
    records=list(csv.DictReader(open(R/'votos.csv')));times=list(csv.DictReader(open(R/'tiempos.csv')))
    rec={(v['idx'],v['method']):v for v in records}
    rapid=list(csv.DictReader(open(R/'votos_rapido.csv')))
    assert len(rapid)==4*360
    for v in rapid:
        base=rec[v['idx'],v['method']]
        assert all(base[k]==val for k,val in v.items()),(base,v)
    cpu=list(csv.DictReader(open(R/'cpu.csv')))
    methods=list(dict.fromkeys(r['method'] for r in records))
    summary={}
    for m in methods:
        A=[r for r in records if r['method']==m]
        v=np.array([int(r['reads']) for r in A])
        dt=[int(r['ns_per_image']) for r in times if r['method']==m]
        assert len(A)==360 and len(dt)==9
        info=dict(mean=float(v.mean()),median=float(np.median(v)),minimum=int(v.min()),maximum=int(v.max()),
             p95=float(np.quantile(v,.95)),decisions=np.mean([int(r['decisions']) for r in A]),
             correct=sum(r['y']==r['prediction'] for r in A),resolved=np.mean([int(r['resolved']) for r in A]),
             median_us=float(np.median(dt)/1000))
        us=[int(v['ns_per_image'])/1000 for v in cpu if v['method']==m]
        if us:
            assert len(us)==12
            info.update(median_cpu_us=float(np.median(us)),min_cpu_us=min(us),max_cpu_us=max(us))
        summary[m]=info
        print(m,{k:round(v,3) for k,v in info.items()},flush=True)
    (R/'ahorro.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':main()
