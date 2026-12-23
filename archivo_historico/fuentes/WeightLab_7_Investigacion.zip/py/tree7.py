"""Branch on whichever block most changes the partition function.
Supports equal-byte choice menus. Exact lower envelope by interval secants at every leaf."""
import numpy as np,heapq,json,sys
def tree(Z,H,choice,limit=800):
 g,k,t=Z.shape;J=np.arange(g)
 y=H.mean(2)
 def value(a):return float(np.log(Z[J,a].sum(0)).mean()-y[J,a].sum())
 best=value(choice);sol=choice.copy()
 queue=[];nodes=0;least=np.inf;path=[]
 def add(mask):
    nonlocal nodes,sol,best,least
    nodes+=1
    # Lower planes apply simultaneously to all options, so fixing a choice to assess its reduced cost is valid.
    for step in range(10):
        lo=np.where(mask[:,:,None],Z,np.inf).min(1)
        hi=np.where(mask[:,:,None],Z,-np.inf).max(1)
        L=lo.sum(0);R=hi.sum(0);d=R-L
        beta=np.divide(np.log1p(d/L),d,out=1/L,where=d>0)
        red=(Z.reshape(g*k,t)@beta/t).reshape(g,k)-y
        red[~mask]=np.inf
        lb=float(np.mean(np.log(L)-beta*L)+red.min(1).sum())
        a=red.argmin(1);v=value(a)
        if v<best:sol=a.copy();best=v
        if lb>=best-1.e-11 or mask.sum()==g:
            least=min(least,lb)
            return
        rem=mask&((lb+red-red.min(1,keepdims=True))>best+1e-10)
        if not rem.any() or step==9:break
        mask[rem]=False
    score=np.mean(((hi-lo)*beta)**2,axis=1)
    if score.max()<1e-30:least=min(least,lb);return
    s=int(score.argmax())
    heapq.heappush(queue,(lb,nodes,s,mask))
 add(np.ones((g,k),bool))
 while queue and nodes<limit:
    lb,id,s,mask=heapq.heappop(queue)
    if lb>=best-1e-11:least=min(least,lb);break
    for v in np.flatnonzero(mask[s]):
        new=mask.copy();new[s]=False;new[s,v]=True;add(new)
    path.append([nodes,len(queue),min(least,queue[0][0] if queue else np.inf,best),best])
 low=min(best,least,queue[0][0] if queue else np.inf)
 return dict(nodes=nodes,lower=low,upper=best,gap=best-low,open_nodes=len(queue),path=path,choice=sol.tolist())
if __name__=='__main__':
 tag=sys.argv[1]
 a=np.array(json.load(open('head_'+tag+'.json'))['choices'])
 r=tree(**np.load('mass_'+tag+'.npz'),choice=a)
 print({k:v for k,v in r.items() if k!='path'})
 json.dump(r,open('tree_'+tag+'.json','w'))
