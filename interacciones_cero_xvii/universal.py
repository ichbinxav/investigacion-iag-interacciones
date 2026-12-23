"""API conservadora: acelera solo en el dominio XVII, si no usa X entero."""
import numpy as np
from pathlib import Path
import importlib.util
def load_integer():
    p=Path(__file__).resolve().parents[1]/'interacciones_cero_x'/'exact.py'
    s=importlib.util.spec_from_file_location('reference_x',p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
integer=load_integer()
class ExactRank:
    def __init__(self,W,u=None):
        if W.dtype!=np.float32 or W.ndim!=2 or len(W)<3 or not np.isfinite(W).all():raise ValueError('W finita binary32')
        self.w=np.array(W,copy=True,order='C');self.w.flags.writeable=False
        self.index=None
        if W.shape[1]==512:
            from motor import Index
            try:self.index=Index(self.w,np.zeros(512,'f') if u is None else u)
            except (ValueError,np.linalg.LinAlgError):pass
    def top3(self,x):
        if x.dtype!=np.float32 or x.shape!=(self.w.shape[1],) or not np.isfinite(x).all():raise ValueError('x finito binary32')
        if self.index is not None:
            try:return self.index.ask(x)[:3].tolist()
            except ValueError:pass
        return integer.rank(self.w,x)
