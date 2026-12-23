"down_proj (4864 entradas), 1 de cada 10 filas"
import sys,time,json;T0=time.time();import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import torch,numpy as np,modelo as M,comp,repaso;torch.set_num_threads(1)
R=sys.argv[1]+'/compensacion_05B/';NC=int(sys.argv[3]);CA=int(sys.argv[4]);ic=np.load(R+'ids_cal.npy');ie=np.load(R+'ids_examen.npy');p=M.Pesos();e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];Em=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape']);ws=[p.capa(i) for i in range(CA+1)];w=ws[-1];W=np.ascontiguousarray(p.mat(f'model.layers.{CA}.mlp.down_proj')[::10])
def act(I):
 x=torch.from_numpy(np.array(Em[I])).view(torch.bfloat16).float()
 for u in ws[:-1]:x=M.paso(x,u)
 x=M.s_o(x,M.e_o(M.e_qkv(x,w),w),w);return M.e_down(M.e_mlp(x,w),w).reshape(-1,4864)
H=torch.zeros(4864,4864)
for j in range(0,NC,4):y=act(ic[j:j+4,:512]);H.addmm_(y.T,y)
H=(H/(NC*512)).numpy();V={'res':[act(ic[j:j+4,:512]).numpy() for j in range(160,168,4)],'exa':[act(ie[j:j+8,:256]).numpy() for j in range(0,854,214)]};print('listo',round(time.time()-T0),flush=True)
# error reservado directo con activaciones: |(W-Y)x|^2/|Wx|^2, sin formar otra matriz de 4864
er=lambda Y,k:sum(float(np.square(x@(W-Y).T).sum()) for x in V[k])/sum(float(np.square(x@W.T).sum()) for x in V[k]);b=int(sys.argv[2])
for q in sys.argv[5].split(','):
 k,am=q.split(':');am=float(am);Y,O,_=comp.cuantiza(W,b,H=H,amort=am,**(dict(modo='escalar',mse=True) if k=='gptq' else {}));r=dict(capa=CA,m='down',b=b,brazo=k,ncal=NC,amort=am,bytes=O.nbytes,cal=comp.error(W,Y,H),res=er(Y,'res'),exa=er(Y,'exa'));open(T+'/amort.jsonl','a').write(json.dumps(r)+'\n');print(r,round(time.time()-T0),flush=True)
