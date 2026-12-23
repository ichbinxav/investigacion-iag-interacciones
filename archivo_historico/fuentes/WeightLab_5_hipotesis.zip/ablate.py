from variants import *
x=np.vstack([load('v4c','cal',i)[:,-1] for i in range(2)])
d=np.vstack([load('safe','cal',i) for i in range(2)])-x
b=d.mean(0)
a=((x-x.mean(0))*(d-b)).sum()/(((x-x.mean(0))**2).sum()+100)
save('affine',a,b-a*x.mean(0));save('bias',b)
idx=np.random.default_rng(42).permutation(512)
def groups(x):
 return np.stack([np.repeat(x[:,idx].reshape(len(x),-1,k).mean(2),k,axis=1)[:,np.argsort(idx)] for k in (2,8,32,128)],1)
z=groups(x);Z=(z-z.mean(0)).transpose(0,2,1).reshape(-1,4).astype(float)
v=np.linalg.solve(Z.T@Z+np.eye(4)*100,Z.T@(d-b).ravel())
save('perm',v,b-v@z.mean(0))
def ab(name,H):
 x=H[:,-1];a=np.fromfile(name+'.patch','<f2').astype('f')
 if name=='bias':return x+a
 if name=='affine':return x*(1+a[0])+a[1:]
 return x+np.einsum('ijk,j->ik',groups(x),a[:4])+a[4:]
src=open('measure.py').read().split("if __name__")[0]
exec(src.replace("['base','cross','geom','joint','haar','kl','combo']","['bias','affine','perm']").replace('apply(k,h)','ab(k,h)'))
for tag in ['test','extra']:
 for i in range(6):measure(tag,i,False)
