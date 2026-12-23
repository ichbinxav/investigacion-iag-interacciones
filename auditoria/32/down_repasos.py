"down_proj (4864 entradas), capa 0, 1 de cada 5 filas"
import sys,time,json;T0=time.time();import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import torch,numpy as np,modelo as M,comp,repaso;torch.set_num_threads(1)
R=sys.argv[1]+'/compensacion_05B/';NC=64;ic=np.load(R+'ids_cal.npy');ie=np.load(R+'ids_examen.npy');p=M.Pesos();e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];Em=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape']);w=p.capa(0);W=np.ascontiguousarray(p.mat('model.layers.0.mlp.down_proj')[::5])
def act(I):
 x=torch.from_numpy(np.array(Em[I])).view(torch.bfloat16).float();x=M.s_o(x,M.e_o(M.e_qkv(x,w),w),w);return M.e_down(M.e_mlp(x,w),w).reshape(-1,4864)
H=torch.zeros(4864,4864)
for j in range(0,NC,4):y=act(ic[j:j+4,:512]);H.addmm_(y.T,y)
H=(H/(NC*512)).numpy();V={'res':[act(ic[j:j+4,:512]).numpy() for j in range(160,176,4)],'exa':[act(ie[j:j+8,:256]).numpy() for j in range(0,854,107)]};print('listo',round(time.time()-T0),flush=True)
# error reservado directo con activaciones: |(W-Y)x|^2/|Wx|^2, sin formar otra matriz de 4864
er=lambda Y,k:sum(float(np.square(x@(W-Y).T).sum()) for x in V[k])/sum(float(np.square(x@W.T).sum()) for x in V[k]);b=int(sys.argv[2])
def an(n,O):Y=repaso.decodifica(O,b,4);r=dict(capa=0,m='mlp.down_proj',b=b,ncal=NC,brazo=f'4est+{n}',bytes=O.nbytes,cal=comp.error(W,Y,H),res=er(Y,'res'),exa=er(Y,'exa'));open(T+'/exp2.jsonl','a').write(json.dumps(r)+'\n');print(r,round(time.time()-T0),flush=True)
repaso.cuantiza(W,b,H,4,2,cada=an)
import resource;print('MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
