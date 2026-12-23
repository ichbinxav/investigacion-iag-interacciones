"error ponderado en ajuste y en reservadas. argv: RAIZ capa ncal matrices bits"
import sys,time,json;T0=time.time();import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import torch,numpy as np,modelo as M,comp,comp64,repaso;torch.set_num_threads(1)
R=sys.argv[1]+'/compensacion_05B/';C=int(sys.argv[2]);NC=int(sys.argv[3]);mats=sys.argv[4].split(',');bits=[int(c) for c in sys.argv[5]];ARMS=sys.argv[6].split(',')
NR=max(16,NC//4);ic=np.load(R+'ids_cal.npy');ie=np.load(R+'ids_examen.npy');p=M.Pesos();e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];Em=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape'])
emb=lambda i:torch.from_numpy(np.array(Em[i])).view(torch.bfloat16).float()
J=dict(cal=emb(ic[:NC,:512]),res=emb(ic[160:160+NR,:512]),exa=emb(ie[::max(1,len(ie)//(2*NR)),:256][:2*NR]));w=None
f8=lambda x,f:torch.cat([f(x[j:j+8]) for j in range(0,len(x),8)])
for i in range(C):w=p.capa(i);J={k:f8(x,lambda y:M.paso(y,w)) for k,x in J.items()}
w=p.capa(C)
def ent(x,m):
 h=M.e_qkv(x,w)
 if m[-6]in'qkv' and 'attn' in m:return h
 h=M.e_o(h,w)
 if 'o_proj' in m:return h
 return M.e_mlp(M.s_o(x,h,w),w)
def gram(x,m):
 H=torch.zeros(896,896)
 for j in range(0,len(x),8):y=ent(x[j:j+8],m).reshape(-1,896);H.addmm_(y.T,y)
 return (H/(x.shape[0]*x.shape[1])).numpy().astype('f8')
print('listo',round(time.time()-T0,1),flush=True);S=open(T+'/exp2.jsonl','a')
for m in mats:
 Hs={k:gram(x,m) for k,x in J.items()};W=p.mat(f'model.layers.{C}.{m}');H=Hs['cal']
 if len(W)>1024:W=np.ascontiguousarray(W[::5])
 for b in bits:
  def an(nom,Y,by,t):
   r=dict(capa=C,m=m,b=b,ncal=NC,brazo=nom,bytes=int(by),s=round(t,1),**{k:comp.error(W,Y,h) for k,h in Hs.items()});S.write(json.dumps(r)+'\n');S.flush();print(C,m,b,'%-12s'%nom,*['%s %.6f'%(k,r[k]) for k in Hs],by,r['s'],round(time.time()-T0),flush=True)
  for q in ARMS:
   t=time.time()
   if q=='gptq':Y,O,_=comp.cuantiza(W,b,H=H,modo='escalar',mse=True);an(q,Y,O.nbytes,time.time()-t)
   elif q=='gptqLS':Y,O,_=repaso.gptq_ajustado(W,b,H);an(q,Y,O.nbytes,time.time()-t)
   else:
    est,k=q.split('x');est=int(est);repaso.cuantiza(W,b,H,est,int(k),cada=lambda n,O:an(f'{est}est+{n}',repaso.decodifica(O,b,est),O.nbytes,time.time()-t))
