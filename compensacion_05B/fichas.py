import sys;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
import numpy as np,modelo as M,hashlib
R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/'
a=M.ids_de('cal',224,512).astype('i4');np.save(R+'ids_cal.npy',a);b=M.ids_de('dev',0,256,todo=True)[152:].astype('i4');np.save(R+'ids_examen.npy',b)
c=M.ids_de('cal',8,512)[:4,:257].astype('i4');print(a.shape,b.shape,'4 ventanas HF son prefijo de cal:',(a[:4,:257]==c).all());print(hashlib.sha256(a.tobytes()).hexdigest(),hashlib.sha256(b.tobytes()).hexdigest())
