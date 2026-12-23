"""Fase 1c: down_proj de la capa 12 (4864 entradas), Hessianas en RAM; cal 0-127 y reservadas 128-159, modelo original."""
import sys,json,time,warnings,resource;warnings.filterwarnings('ignore');R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';sys.path.insert(0,R+'lib')
import torch,numpy as np,modelo as M,comp;torch.set_num_threads(3);dev='mps';T=time.time()
import ligero as G;p=M.Pesos();ids=np.load(R+'ids_cal.npy').astype('i8')[:160,:-1];x=G.embebe(p,ids)
for i in range(13):
 w=G.capa(p.capa(i))
 if i==12:break
 G.recorre(x,lambda y:G.mlp(G.med(y,w),w))
Hs=[]
for a,z in((0,128),(128,160)):
 A=G.Gram(4864)
 for j in range(a,z):y=G.med(x[j:j+1].to(dev),w);A.suma(G.e_down(M.e_mlp(y,w),w))
 Hs.append(A.saca((z-a)*512))
del x;Hc,Hr=Hs;dg=np.diag(Hc).copy();n='model.layers.12.mlp.down_proj';W=p.mat(n);del w;torch.mps.empty_cache();print('H listas',round(time.time()-T),flush=True);F=open(R+'fase1c.jsonl','w')
def an(b,nom,Y,by):
 r=dict(matriz=n,b=b,brazo=nom,res=comp.error(W,Y,Hr),cal=comp.error(W,Y,Hc),bytes=by);F.write(json.dumps(r)+'\n');F.flush();print(b,'%-22s res %.5f cal %.5f'%(nom,r['res'],r['cal']),by,round(time.time()-T),flush=True)
for b in(2,3,4):
 for nom,k in(('codec',dict(diagH=dg)),('codec optima',dict(diagH=dg,regla='optima')),('comp',dict(diagH=dg,H=Hc)),('comp optima',dict(diagH=dg,H=Hc,regla='optima')),('comp sin escala',dict(H=Hc)),('RTN mse',dict(modo='escalar',mse=True)),('GPTQ mse',dict(modo='escalar',H=Hc,mse=True)),('GPTQ minmax',dict(modo='escalar',H=Hc))):
  Y,O,sc=comp.cuantiza(W,b,**k);an(b,nom,Y,O.nbytes+(0 if sc is None else 2*len(sc)))
an(4,'GPTQ oficial',M.Pesos('gptq').mat(n),0)
print('memoria MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,'mps',torch.mps.driver_allocated_memory()/2**20)
