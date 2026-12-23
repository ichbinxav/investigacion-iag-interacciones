import ctypes,os,sys
_lp=ctypes.CDLL('/usr/lib/libproc.dylib')
def m(q):
 u=(ctypes.c_uint64*64)();_lp.proc_pid_rusage(os.getpid(),4,u);print('%-34s huella %5.0f max %5.0f'%(q,u[9]/2**20,u[30]/2**20),flush=True)
sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
m('inicio');import numpy as np;m('numpy');import torch;m('torch');import modelo as M;m('modelo');import comp;m('comp');torch.set_num_threads(3)
def g(q):m(q+' [mps %d/%d]'%(torch.mps.current_allocated_memory()/2**20,torch.mps.driver_allocated_memory()/2**20))
t=torch.zeros(1,device='mps');g('mps init');p=M.Pesos();w0=p.capa(0);g('capa cpu');w={k:v.to('mps') for k,v in w0.items()};g('capa mps');del w0;g('sin copia cpu')
x=torch.randn(4,512,896).to('mps');h=M.e_qkv(x,w);torch.mps.synchronize();g('qkv');H=torch.zeros(896,896,device='mps');M.gram(h,H);torch.mps.synchronize();g('gram 896')
for _ in range(4):a=M.e_o(h,w)
torch.mps.synchronize();g('atencion x4')
y=M.s_o(x,a,w);z=M.e_down(M.e_mlp(y,w),w);torch.mps.synchronize();g('mlp');H=torch.zeros(4864,4864,device='mps');M.gram(z,H);torch.mps.synchronize();g('gram 4864');M.gram(z,H);torch.mps.synchronize();g('gram 4864 bis')
torch.mps.empty_cache();g('empty_cache');h=H.cpu().numpy();g('H a cpu');del H;torch.mps.empty_cache();g('del H')
