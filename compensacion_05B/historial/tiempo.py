import sys,time;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
import torch,numpy as np,modelo as M;torch.set_num_threads(3)
ids=M.ids_de('cal',8,512);p=M.Pesos();c=M.Cabeza(p);x=c.entra(ids[:,:-1])
for i in (3,4,5):
 t=time.time();w=p.capa(i);t1=time.time();h=M.e_qkv(x,w);t2=time.time();a=M.e_o(h,w);t3=time.time();y=M.s_o(x,a,w);h=M.e_mlp(y,w);z=M.e_down(h,w);t4=time.time();y=M.s_down(y,z,w);t5=time.time()
 H=torch.zeros(4864,4864);M.gram(z,H);t6=time.time();print('capa %.2f norma %.2f atencion %.2f mlp %.2f down %.2f gram %.2f'%(t1-t,t2-t1,t3-t2,t4-t3,t5-t4,t6-t5))
t=time.time();c.nll(x[:,:256],ids[:,1:257]);print('nll 8x256',time.time()-t)
