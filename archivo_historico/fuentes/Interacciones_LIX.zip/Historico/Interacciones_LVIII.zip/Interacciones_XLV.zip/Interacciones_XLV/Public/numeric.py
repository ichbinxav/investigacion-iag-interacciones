# Numerical unit test only. Random abstract arrays.
import numpy as np,pandas as pd,logging,sys
from scipy.sparse import csr_matrix
rng=np.random.default_rng(45)
a=rng.normal(size=(256,16));b=rng.normal(size=(16,32));y=a@b+.01*rng.normal(size=(256,32))
if sys.argv[1]=='ridge':
 from linear_deconvolution import LM_decon_reg
 class Data:
    def save_deconvolution(self,v,m):self.v=v.values
 for n in (256,128):
    z=Data();z.design_matrix=pd.DataFrame(a[:n]);z.features=pd.DataFrame(y[:n])
    LM_decon_reg(z,method="ridge",top_alpha=.01)
    print(n,np.linalg.norm(z.v-b)/np.linalg.norm(b))
else:
 from FR_Perturb.FR_Perturb import factorize_recover
 for n in (256,128):
    est=factorize_recover(np.asfortranarray(y[:n].T,dtype='float32'),csr_matrix(a[:n]),8,.05,logging,alpha=.01,iter=5)[0]
    print(n,est.shape,np.linalg.norm(est-b)/np.linalg.norm(b))
