"""Exploratory spectral multiplexing. Requires independent mask control by band."""
exec(open(__file__.replace('stagger.py','ada46.py')).read().split('for l in (lab,merges')[0])
from scipy.ndimage import gaussian_filter1d
# Set A is the same Ward merge as common-mask acquisition.
# Set B penalizes region pairs used in A. No access to infrared values for pairing.
dis=sd.squareform(sd.pdist(f))
dis+=(merges[:,None]==merges[None,:])*2;np.fill_diagonal(dis,0)
alt=cut_tree(linkage(sd.squareform(dis),method='average'),n_clusters=189).ravel()
count=int(sys.argv[3]) if len(sys.argv)>3 else 189
if count==378: labels=[lab,lab]
else:
 first=cut_tree(linkage(f,method='ward'),n_clusters=count).ravel()
 dis=sd.squareform(sd.pdist(f))+(first[:,None]==first[None,:])*2;np.fill_diagonal(dis,0)
 second=cut_tree(linkage(sd.squareform(dis),method='average'),n_clusters=count).ravel()
 labels=[first[lab],second[lab]]
maps=[matrix(l) for l in labels]
v=[m@y[:,j::2] for j,m in enumerate(maps)]
h=[m@g for m in maps]
beta=[np.linalg.lstsq(np.c_[b,np.ones(count)],q,rcond=None)[0][:1] for b,q in zip(h,v)]
B=np.stack(beta,-1).reshape(1,-1)
p=np.empty((len(g),162))
def exact(p):
 for j,(l,m) in enumerate(zip(labels,maps)):
    p[:,j::2]+=(v[j]-m@p[:,j::2])[l]
p[:]=g@B;exact(p)
grid=np.arange(len(g)).reshape(120,120)
edge=np.vstack([np.c_[grid[:-1].ravel(),grid[1:].ravel()],np.c_[grid[:,:-1].ravel(),grid[:,1:].ravel()]])
w=.015+np.exp(-abs(g[edge[:,0]]-g[edge[:,1]]).ravel()/(.22*g.std()))
W=sp.coo_matrix((w,edge.T),shape=(len(g),len(g))).tocsr()
W=W+W.T
L=sp.diags(W.sum(1).A.ravel())-W
for i in range(32):
 p-=.12*(L@(p-g@B))
 # Spectral curvature penalty with first-difference operator and Neumann endpoints
 d=np.diff(p,axis=1)*.2
 p[:,1:]-=d;p[:,:-1]+=d
 exact(p)
report('stagger',count,p)
print('max mean mismatch',max(abs(m@p[:,j::2]-v[j]).max() for j,m in enumerate(maps)))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
