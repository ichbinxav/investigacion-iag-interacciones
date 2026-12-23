import os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C=np.load(R+'/wl28_salida/calib_estados.npy',mmap_mode='r').reshape(-1,3584); c=np.array(C[::max(1,len(C)//12000)]).astype('f4')
import torch; t=torch.from_numpy(c).to('mps'); S=(t.T@t).cpu().double().numpy(); w,U=np.linalg.eigh(S); U=U[:,::-1][:,:256].astype('f4').copy(); w=w[::-1]; np.save(sys.argv[1],U); print('energia fuera de K direcciones:',{k:round(float(1-w[:k].sum()/w.sum()),4) for k in(16,64,256)})
