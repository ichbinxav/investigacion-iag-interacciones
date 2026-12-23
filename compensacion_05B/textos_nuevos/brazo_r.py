"""Anade rotB y uniB: Hadamard + compensacion con UN estado (escalar), tabla aprendida o uniforme (../estados64/tablas0.npz).
Anade el brazo gptqfB: GPTQ reforzado (../estados64/gptqf.py).
Anade el brazo compsB: 64 estados, tabla aprendida, compensacion y sin escala (../estados64).
Derivado de brazo.py (mismo metodo): cambia solo la calibracion (CAL=wiki|tres) y los textos del examen.
UN brazo completo, capa a capa, calibrando cada capa con la salida ya cuantizada de las anteriores.
Uso: brazo.py BRAZO. Brazos: orig gptq_of awq_of | codecB (actual) compB (compensado, misma escala, mismos bytes)
codecqB (escala optima, sin compensar) compnB (compensado, sin escala) gptqB rtnB (cuadricula escalar, escala por MSE).
Sin parciales en disco: los codigos viven en RAM y TODA evaluacion decodifica desde esos bytes."""
import sys,time,json,os,hashlib,warnings,pathlib,resource;warnings.filterwarnings('ignore');T0=time.time()
R=pathlib.Path('/private/tmp/claude-501/s/042050857586/scratchpad/compensacion');sys.path.insert(0,str(R/'lib'))
sys.path[:0]=[str(pathlib.Path(__file__).resolve().parent.parent/'estados64')]
import torch,numpy as np,modelo as M,comp,ligero as G,comp64 as K,vq,gptqf as F;torch.set_num_threads(3)
dev='mps';NCAL=int(os.environ.get('NCAL',128));CAPAS=int(os.environ.get('CAPAS',M.NL));OUT=R/os.environ.get('SALIDA','resultados');OUT.mkdir(exist_ok=True)
EXAMEN=False
if 1:
 for l in open(R/'PROTOCOLO.sha256'):h,f=l.split();assert hashlib.sha256(open(R/f,'rb').read()).hexdigest()==h,f
br=sys.argv[1];b=int(br[-1]) if br[-1].isdigit() else 0;tipo=br.rstrip('234')
if (OUT/f'{br}.json').exists():sys.exit('ya hecho')
OPC=dict(rot=dict(H=1,modo='r0'),uni=dict(H=1,modo='r0'),gptqf=dict(H=1,modo='gf'),comps=dict(H=1,modo='r64'),codec=dict(diag=1),comp=dict(diag=1,H=1),codecq=dict(diag=1,regla='optima'),compn=dict(H=1),gptq=dict(H=1,modo='escalar',mse=True),rtn=dict(modo='escalar',mse=True))
o=OPC[tipo] if b else {};modo=o.get('modo','rejilla');p=M.Pesos({'gptq_of':'gptq','awq_of':'awq'}.get(br,'base'))
import ctypes
_lp=ctypes.CDLL('/usr/lib/libproc.dylib')
def mem():
 "Huella fisica (actual y maxima de por vida) segun proc_pid_rusage v4; no cuenta paginas limpias del archivo del modelo."
 u=(ctypes.c_uint64*64)();_lp.proc_pid_rusage(os.getpid(),4,u);return f'huella {u[9]/2**20:.0f} MB, maxima {u[30]/2**20:.0f} MB'
AQ=pathlib.Path(__file__).resolve().parent
def tokens(q):return np.load((R/'ids_cal.npy') if q=='cal' and os.environ['CAL']=='wiki' else AQ/f'ids_{q}.npy').astype('i8')
def crudo(n):
 e=p.st.h[n];a,z=e['data_offsets'];v=torch.from_numpy(np.array(p.st.mm[p.st.off+a:p.st.off+z]).view('i2').reshape(e['shape']));return v.view(torch.bfloat16 if e['dtype']=='BF16' else torch.float16)
def otro(O):
 "decodificador aparte para 4 bits: medio byte bajo primero"
 if O.shape[2]==66:return comp.reconstruye(O,4,None,'escalar')
 a=O[:,:,3:];q=np.empty(a.shape[:2]+(128,),'f');q[...,0::2]=a&15;q[...,1::2]=a>>4;return ((q-O[:,:,2:3])*np.frombuffer(O[:,:,:2].tobytes(),'<f2').reshape(O.shape[0],O.shape[1],1).astype('f')).reshape(O.shape[0],-1)
TAB=np.ascontiguousarray(np.load(pathlib.Path(__file__).resolve().parent.parent/'estados64/tablas0.npz')[br],'f') if modo=='r0' else None
cod=[];err={};nb=0;sha=hashlib.sha256()
if b:
 usa=bool(o.get('H') or o.get('diag'));cal=tokens('cal')[:NCAL,:-1] if usa else None;x=G.embebe(p,cal) if usa else None
 for i in range(CAPAS):
  w=G.capa(p.capa(i));C={}
  def cuantiza(nombres,entrada,n):
   global nb
   Hd=Hf=None
   if usa:
    A=G.Gram(n,not o.get('H'))
    for y in x:A.suma(entrada(y))
    H=A.saca(NCAL*512);Hf=H if o.get('H') else None;Hd=(np.diag(H).copy() if H.ndim==2 else H) if o.get('diag') else None
   if i==0 and os.environ.get('SALIDA')=='humo':print('  H',nombres[0],mem())
   for m in nombres:
    W=p.mat(f'model.layers.{i}.{m}');Y,O,sc=K.cuantiza(W,b,H=Hf) if modo=='r64' else K.cuantiza(W,b,H=Hf,v=0,T=TAB) if modo=='r0' else F.mejor(W,b,Hf) if modo=='gf' else comp.cuantiza(W,b,H=Hf,diagH=Hd,modo=modo,mse=o.get('mse',False),regla=o.get('regla','actual'));assert np.isfinite(Y).all()
    if i in(0,CAPAS-1):
     d=float(np.abs(Y-(np.concatenate([vq.decodifica(q.reshape(-1,q.shape[2]),b,6,1,K.TB[f'b{b}_v6'],0) for q in np.array_split(O,32)]).reshape(Y.shape) if modo=='r64' else otro(O) if modo=='gf' else vq.decodifica(O.reshape(-1,O.shape[2]),b,0,1,TAB,0).reshape(Y.shape) if modo=='r0' else comp.reconstruye(O,b,sc,modo))).max());assert d<1e-4*np.abs(Y).max(),('decodificador',m,d)
    s=None if sc is None else sc.astype('f2');C[m]=(O,s);sha.update(O.tobytes());nb+=O.nbytes
    if s is not None:sha.update(s.tobytes());nb+=s.nbytes
    err[f'{i}.{m}']=[float(np.square(W-Y).sum()/np.square(W).sum()),comp.error(W,Y,Hf) if Hf is not None else None];w[m]=G.sube(m,Y)
  def avanza(f):
   if usa:G.recorre(x,f)
  cuantiza(M.MATS[:3],lambda y:M.e_qkv(y,w),M.D);cuantiza(M.MATS[3:4],lambda y:M.e_o(M.e_qkv(y,w),w),M.D);avanza(lambda y:G.med(y,w))
  cuantiza(M.MATS[4:6],lambda y:M.e_mlp(y,w),M.D);cuantiza(M.MATS[6:],lambda y:G.e_down(M.e_mlp(y,w),w),4864);avanza(lambda y:G.mlp(y,w))
  if i<2 and os.environ.get('SALIDA')=='humo':print('  fin cuantizar',mem())
  cod.append(C);del w;torch.mps.empty_cache();print(br,'capa',i,round(time.time()-T0),'s',mem(),flush=True)
 if usa:del x
r=dict(elegidos=F.CUENTA,brazo=br,b=b,bytes_internos=nb,sha_carga=sha.hexdigest(),dev=dev,ncal=NCAL,capas=CAPAS,err=err,s_cuantizar=round(time.time()-T0))
def evalua(ids):
 ctypes.CDLL(None).malloc_zone_pressure_relief(None,ctypes.c_size_t(0))
 x=G.embebe(p,ids[:,:-1])
 for i in range(CAPAS):
  w=p.capa(i,mats=not b)
  if b:w.update({m:torch.from_numpy(K.decodifica(O,b) if modo=='r64' else K.decodifica(O,b,0,TAB) if modo=='r0' else F.lee(O,b) if modo=='gf' else comp.decodifica(O,b,None if s is None else s.astype('f'),modo)) for m,(O,s) in cod[i].items()})
  w=G.capa(w);G.recorre(x,lambda y:G.mlp(G.med(y,w),w))
 del w;torch.mps.empty_cache();E=G.vocab(p);n=p.crudo('model.norm.weight').to(dev)
 l=G.nll(x,ids[:,1:],E,n);del E;torch.mps.empty_cache();assert np.isfinite(l).all();return l
l=np.concatenate([evalua(tokens('cal')[a:a+32]) for a in(160,192)]);r['nll_ensayo']=l.tolist();print(br,'ensayo (cal reservada) PPL %.4f'%np.exp(l.mean()),round(time.time()-T0),'s',mem(),flush=True)
if os.environ.get('CONTRASTE')=='1':r['nll_hf4']=evalua(tokens('cal')[:4,:257]).tolist();print('4 ventanas HF:',r['nll_hf4'])
d=tokens('nuevos');l=np.concatenate([evalua(d[k:k+54]) for k in range(0,len(d),54)]);assert len(l)==len(d)
(OUT/'sellado').mkdir(exist_ok=True);np.save(OUT/'sellado'/f'{br}.npy',l)      # no se imprime; lo abre analiza_nuevos.py
r['s_total']=round(time.time()-T0);json.dump(r,open(OUT/f'{br}.json','w'));print(br,F.CUENTA,'FIN bytes',nb,'t',r['s_total'],mem(),flush=True)
