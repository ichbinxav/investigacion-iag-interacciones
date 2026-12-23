"""Fit output corrections on calibration windows only. No hold-out score enters fitting."""
from model import *
from pathlib import Path
C=np.load('cal.npy')
def fit():
 y=np.load('Y1.24.npy');s=Model(70,'safe').hidden(C)
 d=s.mean(0)-y.mean(0)
 # fit a ridge slope per hidden channel (shrink toward 1) and a bias 
 u=y-y.mean(0);v=s-s.mean(0)
 a=np.clip(((v-u)*u).sum(0)/((u*u).sum(0)+len(C)*128*.25),-.5,.5).astype('<f2')
 b=(d-a*y.mean(0)).astype('<f2')
 Path('bias6.dat').write_bytes(d.astype('<f2').tobytes())
 Path('ridge6.dat').write_bytes(a.tobytes()+b.tobytes())
def run():
 from eval6 import run as score
 old=Model.hidden
 for mode in ('bias6','ridge6'):
    patch=np.fromfile(mode+'.dat','<f2').astype('f')
    a,b=(0,patch) if len(patch)==512 else np.split(patch,2)
    def fixed(self,ids,hook=None):
        h=old(self,ids,hook)
        return h*(1+a)+b
    Model.hidden=fixed
    tag=Model(70,'c124')
    size=tag.bytes+patch.size*2
    assert 8*size/tag.total<=2.5
    print(mode,size,size*8/tag.total,tag.eval(np.load('dev.npy'))['ppl'],flush=True)
    score('bridge')
    Path('bridge_hold.npy').replace(mode+'_hold.npy')
    Model.hidden=old
if __name__=='__main__':
 # run link uses an alternate name so original losses are never overwritten
 fit()
 run()
