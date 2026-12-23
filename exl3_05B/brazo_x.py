"""Un brazo de la prueba contra EXL3 (Qwen2.5-0.5B). Brazos: exl3_3 exl3_4 | comps3 comps4 (64 estados + compensacion) | rot4 rot3 (sin rejilla).
Los nuestros se calibran capa a capa con las 250 x 2048 fichas de EXL3 (estados en float16). Vocabulario, normas y sesgos originales en todos.
Toda evaluacion descodifica desde los bytes. KL(original||brazo) y perdida por texto quedan selladas sin imprimir; solo se imprime el ensayo."""
import sys,os,json,time,hashlib,pathlib,ctypes,warnings;warnings.filterwarnings('ignore');T0=time.time()
A=pathlib.Path(__file__).resolve().parent;S='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib';sys.path[:0]=[str(A),str(A.parent/'compensacion_05B/estados64'),S]
import numpy as np,torch,modelo as M,ligero as G,comp,comp64 as K;torch.set_num_threads(3);dev='mps'
br=sys.argv[1];tipo,b=br.rstrip('34').rstrip('_'),int(br[-1]);CAPAS=int(os.environ.get('CAPAS',M.NL));NCAL=int(os.environ.get('NCAL',250));OUT=A/os.environ.get('SALIDA','resultados');(OUT/'sellado').mkdir(parents=True,exist_ok=True)
if (OUT/f'{br}.json').exists():sys.exit('ya hecho')
_lp=ctypes.CDLL('/usr/lib/libproc.dylib')
def mem():u=(ctypes.c_uint64*64)();_lp.proc_pid_rusage(os.getpid(),4,u);return f'memoria {u[9]/2**20:.0f} MB, maxima {u[30]/2**20:.0f}'
p=M.Pesos('base');cod=[];err={};nb=0;sha=hashlib.sha256();TR=128                       # trozos de fichas para el MLP
TAB=np.ascontiguousarray(np.load(A.parent/'compensacion_05B/estados64/tablas0.npz')[f'rot{b}'],'f') if tipo=='rot' else None
class Gram(G.Gram):                       # simetrica: solo de la diagonal hacia la derecha; el resto se refleja al sacar
 def suma(s,e):
  e=e.reshape(-1,s.n)
  for i,h in enumerate(s.H):h[:,i*512:].addmm_(e[:,i*512:i*512+512].T,e[:,i*512:])
 def saca(s,t):
  H=super().saca(t)
  for a in range(0,s.n,512):H[a+512:,a:a+512]=H[a:a+512,a+512:].T
  return H
lee=lambda O:K.decodifica(O,b) if tipo=='comps' else K.decodifica(O,b,0,TAB)
if tipo=='exl3':
 import exl3 as X;r_=X.Remoto(b)
 for i in range(CAPAS):
  C={}
  for m in M.MATS:
   g=C[m]=r_.matriz(f'model.layers.{i}.{m}');nb+=X.nbytes(g)
   for t in('trellis','suh','svh'):sha.update(g[t].tobytes())
   if i in(0,12,23):W=p.mat(f'model.layers.{i}.{m}');err[f'{i}.{m}']=float(np.square(W-X.descodifica(g)).sum()/np.square(W).sum())
  cod.append(C)
 lee=X.descodifica;print(br,'leido de internet %.1f MB, sin guardar'%(r_.leido/1e6),round(time.time()-T0),'s',mem(),flush=True)
else:
 cal=np.load(A/'ids_cal.npy').astype('i8')[:NCAL];x=[y.half() for y in G.embebe(p,cal)]
 troz=lambda y:y.reshape(-1,1,512,M.D).unbind(0)
 for i in range(CAPAS):
  w=G.capa(p.capa(i));C={}
  def cuantiza(nombres,entrada,n):
   global nb
   Q=Gram(n)
   for j,y in enumerate(x):
    for e in entrada(y.float()):Q.suma(e)
    if j%8==7:torch.mps.synchronize()
   H=Q.saca(cal.size)
   for m in nombres:
    W=p.mat(f'model.layers.{i}.{m}');Y,O,_=K.cuantiza(W,b,H=H) if tipo=='comps' else K.cuantiza(W,b,H=H,v=0,T=TAB);assert np.isfinite(Y).all()
    C[m]=O;sha.update(O.tobytes());nb+=O.nbytes;err[f'{i}.{m}']=[float(np.square(W-Y).sum()/np.square(W).sum()),comp.error(W,Y,H)];w[m]=G.sube(m,Y)
  def avanza(f):
   for j,y in enumerate(x):
    x[j]=f(y.float()).half()
    if j%8==7:torch.mps.synchronize()
  cuantiza(M.MATS[:3],lambda y:[M.e_qkv(y,w)],M.D);cuantiza(M.MATS[3:4],lambda y:[M.e_o(M.e_qkv(y,w),w)],M.D);avanza(lambda y:G.med(y,w))
  cuantiza(M.MATS[4:6],lambda y:[M.e_mlp(y,w)],M.D);cuantiza(M.MATS[6:],lambda y:[G.e_down(M.e_mlp(z,w),w) for z in troz(y)],4864);avanza(lambda y:torch.cat([G.mlp(z,w) for z in troz(y)],1))
  assert all(bool(torch.isfinite(y).all()) for y in x[::50]);cod.append(C);del w;torch.mps.empty_cache();print(br,'capa',i,round(time.time()-T0),'s',mem(),flush=True)
 del x;torch.mps.empty_cache()
t1=time.time()-T0
def estados(ids,original):
 x=G.embebe(p,ids[:,:-1])
 for i in range(CAPAS):
  w=p.capa(i,mats=original)
  if not original:w.update({m:torch.from_numpy(lee(O)) for m,O in cod[i].items()})
  w=G.capa(w);G.recorre(x,lambda y:G.mlp(G.med(y,w),w))
 n=p.crudo('model.norm.weight').to(dev);return [M.rms(a,n).reshape(-1,M.D) for a in x]
def mide(ids):
 "Por texto: KL(original||brazo), perdida del original y del brazo. Dos pasadas por el vocabulario."
 T=ids.shape[1]-1;P,Q=estados(ids,True),estados(ids,False);E=G.vocab(p);y=torch.from_numpy(ids[:,1:].reshape(-1));Z=[];sal=[];k0=0
 for u,v in zip(P,Q):
  a=c=None
  for e in E:e=e.float().T;q=torch.logsumexp(u@e,1);s=torch.logsumexp(v@e,1);a=q if a is None else torch.logaddexp(a,q);c=s if c is None else torch.logaddexp(c,s)
  kl=torch.zeros(len(u),device=dev);l=torch.zeros((2,len(u)),device=dev);yy=y[k0:k0+len(u)];k0+=len(u)
  for k,e in enumerate(E):
   e=e.float().T;lp=u@e-a[:,None];lq=v@e-c[:,None];kl+=(lp.exp()*(lp-lq)).sum(1);s=((yy//2374)==k).nonzero()[:,0]
   if len(s):j=(yy[s]-k*2374).to(dev);s=s.to(dev);l[0,s]=-lp[s,j];l[1,s]=-lq[s,j]
  sal.append(torch.cat([kl[None],l]).cpu().double());torch.mps.synchronize()
 r=torch.cat(sal,1).reshape(3,-1,T).mean(2).numpy();assert np.isfinite(r).all();return r
e=mide(np.load(A/'ids_ensayo.npy').astype('i8'));print(br,'ensayo KL %.5f, perplejidad original %.4f, brazo %.4f'%(e[0].mean(),*np.exp(e[1:].mean(1))),round(time.time()-T0),'s',mem(),flush=True)
if os.environ.get('SOLO_ENSAYO'):            # contraste de la medida: CPU, doble precision, log_softmax completo
 i2=np.load(A/'ids_ensayo.npy').astype('i8')[:2];f=lambda o:torch.cat([a.cpu() for a in estados(i2,o)]).double();Eo=torch.from_numpy(np.array(p.st.get('model.embed_tokens.weight'),'f')).double()
 lp,lq=[torch.log_softmax(f(o)[:128]@Eo.T,1) for o in(True,False)];d=mide(i2[:,:129]);yy=torch.from_numpy(i2[0,1:129]);print('contraste CPU: KL %.6f y %.6f; perdida %.6f y %.6f'%(float((lp.exp()*(lp-lq)).sum(1).mean()),d[0,0],-float(lq[range(128),yy].mean()),d[2,0]));sys.exit()
v=np.load(A/'ids_examen.npy').astype('i8');np.save(OUT/'sellado'/f'{br}.npy',mide(v))
json.dump(dict(brazo=br,bytes_internos=nb,sha_carga=sha.hexdigest(),ensayo=e.tolist(),err=err,s_cuantizar=round(t1),s_total=round(time.time()-T0)),open(OUT/f'{br}.json','w'));print(br,'FIN bytes',nb,round(time.time()-T0),'s',mem(),flush=True)
