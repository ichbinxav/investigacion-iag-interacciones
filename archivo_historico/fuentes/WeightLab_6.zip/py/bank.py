from source6 import *
RATES=[1.,1.38,1.65,2.,2.4,2.85,3.35,3.9,4.55,5.25]
mu=B.mean(0)
W=B-mu
X=np.load('X.npy')
u=np.load('70_dir.npy');u/=np.linalg.norm(u)
def prefix(a):
 return b'P'+frame(u.tobytes())+frame(a.astype('f').tobytes())
def makebank():
 P=Path('bank');P.mkdir(exist_ok=True)
 plan=factor(X-(X@u.T)@u,.12)
 for i,w in grid(W):
    a=w@u.T;res=w-a@u
    for j,r in enumerate(RATES):
        path=P/f'{i}-{j}'
        if not path.exists():path.write_bytes(prefix(a)+encode0(res,r,plan))
    print(i,flush=True)
if __name__=='__main__':makebank()
