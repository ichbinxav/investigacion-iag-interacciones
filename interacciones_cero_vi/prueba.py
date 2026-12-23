from motor import plan,oracle
import numpy as np,random,json,itertools as it,sys,zipfile,io
from sklearn.datasets import load_digits
from pathlib import Path
rng=random.Random(23)
def brute(groups,x):
    for k in range(len(x)+1):
        for S in it.combinations(range(len(x)),k):
            if len({max(v)[1] for v in it.product(*[([x[i]] if i in S else g) for i,g in enumerate(groups)])})==1:return k
def check(b,x,h,k=None):
    win,seen,exact=plan(b,x.__getitem__)
    c=oracle(b,x)
    assert (k is None or k==c) and win==-max(x)[1] and c<=len(seen)<=c+1 and exact==(len(seen)==c)
    h[0]+=1;h[1]+=len(x);h[2]+=len(seen);h[3]+=c;h[4]+=int(exact);h[5]+=int(c>0)
def synthetic():
    h=[0]*6
    for _ in range(3000):
        G=[[(rng.randrange(8),-3*i-rng.randrange(3)) for _ in range(rng.randint(1,4))] for i in range(rng.randint(1,6))]
        x=list(map(rng.choice,G))
        b=[(min(g),max(g),len({v[1] for v in g})==1) for g in G]
        check(b,x,h,brute(G,x))
    return h
def real(rows,size,step,cap=None):
    h=[0]*6
    for row in rows:
        b=[];x=[]
        for i in range(0,len(row),size):
            a=row[i:i+size]
            low=[(v//step*step,-i-j) for j,v in enumerate(a)]
            high=[(min(v+step-1,cap) if cap!=None else v+step-1,j) for v,j in low]
            l=max(low)
            b.append((l,max(high),all(j==l[1] or (v,j)<l for v,j in high)))
            x.append(max((v,-i-j) for j,v in enumerate(a)))
        check(b,x,h)
    return h
with zipfile.ZipFile(sys.argv[1]) as z:
    a=np.load(io.BytesIO(z.read('potencia.npy')))
a=a[a>=0].tolist()
digits=load_digits().data.astype(int).tolist()
r={'sintetico':synthetic()}
for n in [1440,len(a)]:
    rows=[a[i:i+n] for i in range(0,len(a),n)]
    for g in [1,15] if n==1440 else [15]:
        r[f'UCI_{n}_{g}']=real(rows,g,256)
for g in [1,8]:r[f'digits_{g}']=real(digits,g,4,16)
for g in [1,8]:r[f"digits5_{g}"]=real(digits,g,5,16)
if len(sys.argv)>2:
    import os
    old=os.getcwd();sys.path.insert(0,str(Path(sys.argv[2]).resolve()));os.chdir(sys.argv[2])
    from model import Model
    m=Model(70,"safe")
    W=np.vstack([w for _,w in m.stream("embed_out.weight")]);os.chdir(old)
    assert np.isfinite(W).all()
    bits=W.view(np.uint32);rank=np.where(bits>>31,~bits,bits^np.uint32(2147483648))
    rank[W==0]=2147483648
    r["WL7_16"]=real((row.tolist() for row in rank),16,2**21)
print(r);Path('resultados.json').write_text(json.dumps(r,indent=2)+'\n')
