from run import *
from core import *
T.set_num_threads(1)
def block(a,k):
 return a.reshape(len(a),-1,16,4,16,4).transpose(3,4).reshape(len(a),-1,256,4//k,k,4//k,k).permute(0,2,1,3,5,4,6).reshape(len(a),256,-1,k*k)
def groups(a):
 return [*block(a[:,[0,1,2,3,5,6,7,9]],4).unbind(2),*block(a[:,8:9],2).unbind(2)]
def flat(a):return T.cat(groups(a),-1).double().numpy()
@T.no_grad()
def main():
 h=read('xl47');C=np.zeros((144,144))
 for j,(_,y,_,_) in enumerate(load('v0.parquet')):
    if j==8:break
    err=flat(y-predict(h,sense(y))).reshape(-1,144)
    C+=err.T@err
 C/=512*256
 np.save('cov.npy',C)
 def data(w):
    a=w/984
    v=a@C
    return v@v,v@a
 vals,vec=np.linalg.eigh(C)
 ix=[16]*8+[4]*4
 def rank(v):return robust_weights(np.split(v,np.cumsum(ix)[:-1]))
 def centerw(v):return v-np.repeat((np.add.reduceat(v,np.cumsum([0]+ix[:-1]))/ix),ix)
 W=[centerw(rank(v)) for v in [np.arange(144),*vec.T[::-1][:16]]]
 for noise in [0,.1,1,10]:
    print(noise,choose([(w,1/984) for w in W],data,[noise]*len(W),[1]*len(W),1/984))
 _,i=choose([(w,1/984) for w in W],data,[0]*len(W),[1]*len(W),1/984)
 np.save('weights.npy',W[i]+np.repeat((np.array(ix)-1)/2,ix))
 with open('joint.csv','w') as f:
    wr=csv.writer(f);wr.writerow(['name','base','fixed','chosen','adaptive','max_drift','lmmse','simple_lmmse'])
    for j,(_,y,names,_) in enumerate(load('v1.parquet')):
        if j==10:break
        p=predict(h,sense(y));e=flat(y-p)
        def rms(e):return np.sqrt((e**2).sum((1,2))/40960)
        def project(w):return e-(e@w)[:,:,None]*w/(w@w)
        def update(w):
            v=C@w
            return rms(e-(e@w)[:,:,None]*(v/(w@v)))
        r=project(W[i])
        wr.writerows(zip(names,rms(e),rms(project(W[0])),rms(r),stats(adapt(p,y,'auto'),y)[0].tolist(),np.max(np.abs(r@W[i]),axis=1),update(W[i]),update(W[0])))
if __name__=='__main__':main()
