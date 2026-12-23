"""L, experimental interface. Coefficients and exposures counted separately."""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import hadamard
@dataclass(frozen=True)
class Instrument:
    error:float
    exposure_s:float
    avoidable_watts:float
    variable_eur_hour:float
    power_eur_kwh:float
    def __post_init__(self):
        if not all(np.isfinite(v) and v>=0 for v in vars(self).values()):raise ValueError('nonnegative inputs required')
def budget(device,exposures):
    if exposures<0:raise ValueError()
    sec=device.exposure_s*exposures
    kwh=device.avoidable_watts*sec/3600000
    return {'s':sec,'kWh':kwh,'eur':sec*device.variable_eur_hour/3600+kwh*device.power_eur_kwh}
def usable(x):
    return np.isfinite(x).all()
def evaluate(y,device,*,mode,assumptions_confirmed=False,rows=None,max_changes=None,no_collision=False):
    """y is the residual vector. Error is calibrated in residual units. Walsh inputs are signed pair differences."""
    y=np.asarray(y,dtype=float);eps=device.error
    result={'status':'abstain'}
    if y.ndim!=1 or not usable(y) or not assumptions_confirmed:return result
    if mode=='walsh':
        ids=np.asarray(rows)
        if ids.shape!=y.shape or ids.dtype.kind not in 'iu' or len(np.unique(ids))!=len(y) or min(ids,default=-1)<0 or max(ids,default=256)>255:return result
        A=hadamard(256)[ids]
        d=int((len(ids)-abs(A.sum(0)[1:]).max())//2)
        result.update(distance=d,exposures=2*len(ids))
        if d<9 or max_changes not in [1,2,3]:return result
        limit=2*eps;norm='linf'
    elif mode=='local':
        if len(y)!=56 or not no_collision:return result
        limit=np.sqrt(135)*eps;norm='l2'
        result.update(exposures=56)
    else:return result
    result['budget_one_date']=budget(device,result['exposures'])
    if (abs(y)>eps).sum()>4:
        result.update(status='change')
        if mode=='walsh' and max_changes==1:
            # At any amplitude use interval feasibility, not just sign.
            signs=A*y[:,None];u=np.sort(signs,axis=0)
            feasible=(u[len(y)-5:]-u[:5]<=2*eps).any(0)
            if feasible.sum()==1:result['position']=int(np.flatnonzero(feasible)[0])
    else:result.update(status='bounded',norm=norm,upper=limit)
    return result
if __name__=='__main__':
    d=Instrument(1,1,100,0,.2)
    for k in ['minrows','joint32','joint42','joint56']:
        ids=np.loadtxt(k+'.txt',dtype=int);A=hadamard(256)[ids]
        for j in range(256):
            y=3.1*A[:,j];y[:4]=16
            r=evaluate(y,d,mode='walsh',rows=ids,max_changes=1,assumptions_confirmed=True)
            assert r['position']==j
    assert evaluate(np.zeros(56),d,mode='local',assumptions_confirmed=True)['status']=='abstain'
    assert evaluate(np.zeros(56),d,mode='local',assumptions_confirmed=True,no_collision=True)['status']=='bounded'
    print('1024 singleton checks and abstention passed')
