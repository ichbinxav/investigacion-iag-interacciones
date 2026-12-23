# Reuse the same 256 indices and orientations for three decoders.
from run import *
import inspect
src=inspect.getsource(adapt).replace('def adapt(p,y,mode):','def replay(p,y,policy):').replace('scores=(a@','scores=(blocks(policy)@').replace("if mode=='fixed':","if False:")
exec(src)
@T.no_grad()
def main():
 h=read('xl47');m=read('net256')
 with open('matched.csv','w') as f:
    w=csv.writer(f);w.writerow(['name','method','rmse','angle','peak','other8','noisy'])
    for j,(x,y,names,_) in enumerate(load('v1.parquet')):
        if j==10:break
        q=sense(y);p=predict(h,q);n,s,z=q
        def bic(z,k):
            a=resize(z);return a+F.interpolate(z-avg(a,k),scale_factor=k)
        a=bic(z,4);a[:,4:5]=n;a[:,8:9]=bic(s,2)
        noisy=y+T.randn_like(y)*20
        noisyq=sense(noisy);noisyp=predict(h,noisyq)
        v=adapt(noisyp,noisy,'auto')
        for k,r in [('adaptive',replay(p,y,p)),('oldWeights',replay(predict(m,q),y,p)),('cubic',replay(a,y,p)),('fullXLVI',m(x,z))]:
            if k=='adaptive':assert T.equal(r,adapt(p,y,'auto'))
            keep=[0,1,2,3,5,6,7,9]
            w.writerows(zip(names,[k]*len(y),*[v1.tolist() for v1 in stats(r,y)],stats(r[:,keep],y[:,keep])[0].tolist(),stats(v,y)[0].tolist() if k=='adaptive' else ['']*len(y)))
if __name__=='__main__':main()
