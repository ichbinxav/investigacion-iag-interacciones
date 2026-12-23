import sys,json,struct,ctypes as C,time,resource,numpy as np,scipy.linalg as sl,torch,torch.nn.functional as F
from scipy.special import ndtri
torch.set_num_threads(3);torch.set_grad_enabled(False);np.seterr(all='ignore')
D='/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos/'
MP='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
B="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/"
arm=sys.argv[1];cal=sys.argv[2];b=int(arm[-1]);kind=arm[:-1]
f=open(MP,'rb');n=struct.unpack('<Q',f.read(8))[0];H=json.loads(f.read(n));off=8+n
def fl(k):
  a,z=H[k]['data_offsets'];f.seek(off+a);return (np.frombuffer(f.read(z-a),'<u2').astype('u4')<<16).view('f4').reshape(H[k]['shape']).copy()
ids=np.load(('/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/ids_cal.npy' if cal=='wiki' else B+'textos_nuevos/ids_cal.npy')).astype(int)[:128,:-1];print(ids.shape)
a,z=H['model.embed_tokens.weight']['data_offsets'];E=np.memmap(MP,'<u2','r',off+a,tuple(H['model.embed_tokens.weight']['shape']))
x=torch.from_numpy((np.asarray(E[ids]).astype('u4')<<16).view('f4'));del E
L=C.CDLL(D+'tq.so');vp=C.c_void_p;L.go.argtypes=[vp,vp,C.c_int,C.c_int,C.c_int,vp,vp,vp,vp,C.c_int]
sign=np.random.default_rng(19).choice([-1,1],128).astype('f8')
hd=np.array([[1.]]);
while len(hd)<128:hd=np.block([[hd,hd],[hd,-hd]])
R=(sign[:,None]*hd)            # z = x @ R  (unnormalised), x = z @ R.T/128
K=1<<b
if kind=='compn':
  lut=(ndtri((np.arange(2*K)+.5)/(2*K))*1.35).astype('f4');cs=[[0,2],[3,1],[2,0],[1,3]];S=4
  val=np.array([[lut[(c//2)*4+cs[p][c&1]] for c in range(K)] for p in range(4)],'f4');nx=np.array([[(p&1)*2+(c&1) for c in range(K)] for p in range(4)],'i4')
elif kind=='comps':
  S=64;val=np.load(B+'estados64/tablas64.npz')[f'b{b}_v6'].astype('f4').reshape(64,K).copy();nx=np.array([[((p<<1)|(c&1))&63 for c in range(K)] for p in range(64)],'i4')
else:S=0;val=np.zeros(1,'f4');nx=np.zeros(1,'i4')
def quant(W,G):
  m,n=W.shape;g=n//128;Hh=np.array(G,'f8')
  if S:
    for i in range(g):Hh[:,i*128:i*128+128]=Hh[:,i*128:i*128+128]@(R/128)
    for i in range(g):Hh[i*128:i*128+128]=(R.T/128)@Hh[i*128:i*128+128]
    Z=(W.reshape(m,g,128)@R.astype('f4')).reshape(m,n)
  else:Z=W.copy()
  Hh[np.arange(n),np.arange(n)]+=.01*np.trace(Hh)/n
  # reverse-order Cholesky: Hh = V V^T, V upper
  V=sl.cholesky(np.asfortranarray(Hh[::-1,::-1]),lower=True,overwrite_a=True,check_finite=False)[::-1,::-1];del Hh
  d=np.diag(V).copy();U=(V/d[None,:]).astype('f4');del V;d=d*d
  Er=np.zeros((m,n),'f4');Q=np.empty((m,n),'f4')
  for i in range(g):
    s=slice(i*128,i*128+128);Ug=U[s,s];c=Er[:,:i*128]@U[:i*128,s] if i else 0
    # fold cross-group feedback: want (T-r)Ug == (Z-r)Ug + c
    T=Z[:,s]+(sl.solve_triangular(Ug.astype('f8').T,np.asarray(c,'f8').T,lower=True,unit_diagonal=True).T if i else 0);T=np.ascontiguousarray(T,'f4')
    u=np.ascontiguousarray(Ug,'f4');dd=(d[s]/d[s].mean()).astype('f4');o=np.empty((m,128),'f4')
    L.go(T.ctypes.data,o.ctypes.data,m,S,K,val.ctypes.data,nx.ctypes.data,u.ctypes.data,dd.ctypes.data,4)
    Q[:,s]=o;Er[:,s]=Z[:,s]-o
  return (Q.reshape(m,g,128)@(R.T/128).astype('f4')).reshape(m,n) if S else Q
rec=json.load(open(B+f'textos_nuevos/{cal}/{arm}.json'))['err'];t0=time.time()
def rms(x,w):return x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+1e-6)*w
def gram(it,n):
  G=torch.zeros(n,n)
  for y in it:y=y.reshape(-1,n);G.addmm_(y.T,y)
  return (G/(128*512)).numpy()
P='model.layers.0.';w={}
def do(names,G):
  Gt=torch.from_numpy(G)
  for nm in names:
    W=fl(P+nm+'.weight');Y=quant(W,G);e=torch.from_numpy(W-Y);Wt=torch.from_numpy(W);r=float((e**2).sum()/(Wt**2).sum());h=float(((e@Gt)*e).double().sum()/((Wt@Gt)*Wt).double().sum());p=rec['0.'+nm]
    print('%-18s rel %.6f json %.6f (%+.2f%%) | weighted %.4e json %.4e (%+.2f%%)  %.0fs'%(nm,r,p[0],100*(r/p[0]-1),h,p[1],100*(h/p[1]-1),time.time()-t0),flush=True);w[nm]=torch.from_numpy(Y)
n1=torch.from_numpy(fl(P+'input_layernorm.weight'));n2=torch.from_numpy(fl(P+'post_attention_layernorm.weight'))
do(['self_attn.q_proj','self_attn.k_proj','self_attn.v_proj'],gram((rms(y,n1) for y in x),896))
bias={k:torch.from_numpy(fl(P+f'self_attn.{k}_proj.bias')) for k in'qkv'}
inv=1/(1e6**(torch.arange(0,64,2).float()/64));th=torch.outer(torch.arange(512).float(),inv);co,si=th.cos(),th.sin()
def rot(v):p,q=v[...,:32],v[...,32:];return torch.cat([p*co-q*si,q*co+p*si],-1)
def att(y):
  h=rms(y,n1);q,k,v=[F.linear(h,w[f'self_attn.{c}_proj'],bias[c]).view(512,-1,64).transpose(0,1) for c in'qkv'];q,k=rot(q),rot(k);k=k.repeat_interleave(7,0);v=v.repeat_interleave(7,0)
  s=(q@k.transpose(1,2)/8).masked_fill(torch.triu(torch.ones(512,512,dtype=torch.bool),1),-torch.inf).softmax(-1);return (s@v).transpose(0,1).reshape(512,896)
do(['self_attn.o_proj'],gram((att(y) for y in x),896))
for j in range(128):x[j]+=F.linear(att(x[j]),w['self_attn.o_proj'])
if len(sys.argv)>3:sys.exit()
do(['mlp.gate_proj','mlp.up_proj'],gram((rms(y,n2) for y in x),896))
def dn(y):h=rms(y,n2);return F.silu(F.linear(h,w['mlp.gate_proj']))*F.linear(h,w['mlp.up_proj'])
G=gram((dn(y) for y in x),4864);x=None;do(['mlp.down_proj'],G)
print('maxrss %.0f MB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20))
