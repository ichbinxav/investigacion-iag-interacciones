import sys,warnings,resource;warnings.filterwarnings('ignore');R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';sys.path.insert(0,R+'lib');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import numpy as np,comp,comp_v1,weights
W=weights.ST(weights.BASE).get('model.layers.12.self_attn.q_proj.weight');H=np.load(R+'capt/12_self_attn.q_proj_cal.npy');dg=np.diag(H)
for k in(dict(diagH=dg,H=H),dict(H=H,modo='escalar',mse=True),dict(diagH=dg)):
 a=comp.cuantiza(W,3,**k);b=comp_v1.cuantiza(W,3,**k);print('bytes iguales v1/v2:',(a[1]==b[1]).all(),(a[1]==b[1]).mean(),comp.error(W,a[0],H),comp_v1.error(W,b[0],H.astype('f8')))
print('memoria maxima MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
