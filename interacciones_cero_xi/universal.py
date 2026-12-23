"""Top 3 de reales finitos binary32. El modo entero no requiere AVX512."""
from pathlib import Path
import numpy as np
import importlib.util
path=Path(__file__).resolve().parents[1]/'interacciones_cero_x'/'exact.py'
spec=importlib.util.spec_from_file_location('xi_integer',path)
integer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(integer)

class ExactRank:
    def __init__(self,weights,direction=None,*,accelerate=True):
        if weights.ndim!=2 or len(weights)<3 or weights.dtype!=np.float32 or not np.isfinite(weights).all():
            raise ValueError('Matriz binary32 finita con tres filas o más')
        self.w=np.array(weights,order='C',copy=True)
        self.w.flags.writeable=False
        n,self.d=self.w.shape
        self.stop=n-n%16
        self.index=None
        if not accelerate or self.d>512 or self.stop<80 or n>2**30:return
        from motor import Index
        u=np.zeros(512,'f')
        if direction is not None:
            if direction.shape!=(self.d,) or direction.dtype!=np.float32:raise ValueError
            u[:self.d]=direction
        part=self.w[:self.stop]
        if self.d<512:part=np.pad(part,((0,0),(0,512-self.d)))
        self.index=Index(part,u)

    def top3(self,x):
        if x.shape!=(self.d,) or x.dtype!=np.float32 or not np.isfinite(x).all():
            raise ValueError('Se requiere un estado finito de la dimensión indicada')
        if self.index is None:return integer.rank(self.w,x)
        v=np.ascontiguousarray(x) if self.d==512 else np.pad(x,(0,512-self.d))
        best=list(map(int,self.index.ask(v)[:3]))
        if self.stop==len(self.w):return best
        # The tail can displace prefix winners, never promote a prefix loser.
        ids=sorted(best)+list(range(self.stop,len(self.w)))
        return [ids[i] for i in integer.rank(self.w[ids],x)]

if __name__=='__main__':
    rng=np.random.default_rng(23);count=0
    for d in (1,7,128,511,512,513,1024):
        for n in (3,64,80,81,95,160,301):
            w=rng.standard_normal((n,d)).astype('f')
            a=ExactRank(w);b=ExactRank(w,accelerate=False)
            for x in [np.zeros(d,'f'),w[-1],rng.standard_normal(d).astype('f')]:
                assert a.top3(x)==b.top3(x)
                count+=1
    print(count,'consultas correctas')
