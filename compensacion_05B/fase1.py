"""Fase 1: error ponderado tr(E H E^T)/tr(W H W^T) en activaciones reservadas, 4 matrices."""
import sys,time,json,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import numpy as np,comp,weights
R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';st=weights.ST(weights.BASE);F=open(R+'fase1.jsonl','a')
of={k:weights.ST(getattr(weights,k)) for k in('GPTQ','AWQ')}
for i,m in((0,'self_attn.o_proj'),(12,'self_attn.q_proj'),(6,'mlp.up_proj')):
 n=f'model.layers.{i}.{m}';W=np.ascontiguousarray(st.get(n+'.weight'),'f');Hc=np.load(f'{R}capt/{i}_{m}_cal.npy');Hr=np.load(f'{R}capt/{i}_{m}_res.npy');dg=np.diag(Hc)
 def anota(b,nom,Y,by,s):
  r=dict(matriz=n,forma=W.shape,b=b,brazo=nom,res=comp.error(W,Y,Hr),cal=comp.error(W,Y,Hc),plano=float(np.square(W-Y).sum()/np.square(W).sum()),bytes=by,s=round(s,1));F.write(json.dumps(r)+'\n');F.flush();print(n[13:],b,'%-26s res %.5f cal %.5f plano %.5f'%(nom,r['res'],r['cal'],r['plano']),by,r['s'],flush=True)
 for b in(2,3,4):
  for nom,k in(('codec',dict(diagH=dg)),('comp',dict(diagH=dg,H=Hc)),('comp solo entre grupos',dict(diagH=dg,H=Hc,dentro=False)),('comp sin escala',dict(H=Hc)),
               ('comp amort .001',dict(diagH=dg,H=Hc,amort=.001)),('comp amort .05',dict(diagH=dg,H=Hc,amort=.05)),
               ('RTN minmax',dict(modo='escalar')),('RTN mse',dict(modo='escalar',mse=True)),('GPTQ minmax',dict(modo='escalar',H=Hc)),('GPTQ mse',dict(modo='escalar',H=Hc,mse=True))):
   if m=='mlp.down_proj' and 'amort' in nom and b!=3:continue
   t=time.time();Y,O,sc=comp.cuantiza(W,b,**k);anota(b,nom,Y,O.nbytes+(0 if sc is None else 2*len(sc)),time.time()-t)
 if i!=0 or 1:
  anota(4,'GPTQ oficial',weights.gptq_weight(of['GPTQ'],n),sum(np.diff(of['GPTQ'].h[n+s]['data_offsets'])[0].item() for s in('.qweight','.qzeros','.scales')),0)
import resource;print('memoria maxima MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
