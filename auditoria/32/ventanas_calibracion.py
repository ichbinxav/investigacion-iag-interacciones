"Cuanto baja el error reservado al usar mas ventanas de calibracion (compn, capa 0, original sin cuantizar). Ventanas 224+ sacadas de cal.jsonl con la misma receta"
import sys,time,json;T0=time.time();import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import torch,numpy as np,modelo as M,comp;from tokenizers import Tokenizer;torch.set_num_threads(1)
R=sys.argv[1]+'/compensacion_05B/';m=sys.argv[2];ic=np.load(R+'ids_cal.npy');ie=np.load(R+'ids_examen.npy');tk=Tokenizer.from_file(str(M.CAM/'model/tokenizer.json'));t=[];c=0
for l in open(M.CAM/'data/cal.jsonl'):
 if l.strip():t.append(json.loads(l)['text']);c+=len(t[-1])
 if c>1500000:break
i=np.array(tk.encode('\n\n'.join(t),add_special_tokens=False).ids);N=len(i)//513;A=i[:N*513].reshape(N,513);assert (A[:224]==ic).all();print('ventanas',N,'prefijo igual a ids_cal',round(time.time()-T0,1),flush=True)
p=M.Pesos();e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];Em=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape']);w=p.capa(0)
def ent(x):
 h=M.e_qkv(x,w)
 if m=='self_attn.q_proj':return h
 h=M.e_o(h,w);return h if 'o_proj' in m else M.e_mlp(M.s_o(x,h,w),w)
def G(I):
 H=torch.zeros(896,896)
 for j in range(0,len(I),8):x=torch.from_numpy(np.array(Em[I[j:j+8,:-1]])).view(torch.bfloat16).float();y=ent(x).reshape(-1,896);H.addmm_(y.T,y)
 return H.numpy().astype('f8')
W=p.mat('model.layers.0.'+m);W=np.ascontiguousarray(W[::5]) if len(W)>1024 else W
Hr=G(ic[128:192]);He=G(ie[::4]);H=0;S=open(T+'/ncal.jsonl','a')
for a,z in((0,32),(32,64),(64,128),(224,352),(352,512)):
 if z>N:break
 H=H+G(A[a:z]);n=z-(96 if z>128 else 0)
 for b in(3,4):
  Y=comp.cuantiza(W,b,H=H/n/512)[0];r=dict(m=m,b=b,ncal=n,cal=comp.error(W,Y,H),res=comp.error(W,Y,Hr),exa=comp.error(W,Y,He));S.write(json.dumps(r)+'\n');S.flush();print(m,b,n,*['%s %.6f'%(k,r[k]) for k in('cal','res','exa')],round(time.time()-T0),flush=True)
