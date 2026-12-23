from range7 import *
import numpy as np, time
from lexicon import lex
from pathlib import Path
C=Path('/tmp/pre9')
def main():
 C.mkdir(exist_ok=True)
 for i in range(28):
    p=C/f'd{i}.raw'
    if (C/f'{i}.done').exists() or p.exists():continue
    while len(list(C.glob('d*.raw')))>=5:time.sleep(1)
    a,b=offsets('model.layers.%d.mlp.down_proj.weight'%i)
    tmp=p.with_suffix('.part')
    subprocess.run(['curl','-fsSL','--max-time','150','--retry','4','--range',f'{a}-{b-1}',URL,'-o',str(tmp)],check=True)
    assert tmp.stat().st_size==b-a
    print(i,a,b,hashlib.sha256(tmp.read_bytes()).hexdigest(),flush=True)
    tmp.rename(p)
def utf():
 B,M,S=lex()
 ix=np.flatnonzero((M>0)|S)
 print(len(ix),ix[-1],len(B),(M>0).sum(),S.sum(),flush=True)
 np.save('rows.npy',ix)
 a,b=bounds(-1)
 task=subprocess.Popen(['curl','-fsSL','--max-time','220','--range',f'{a}-{b-1}',URL],stdout=subprocess.PIPE)
 keep=[];sha=hashlib.sha256()
 for j in range(0,151936,512):
    size=min(512,151936-j)
    z=task.stdout.read(size*3072)
    assert len(z)==size*3072
    sha.update(z)
    keep.append(np.frombuffer(z,'<u2').reshape(size,-1)[ix[(ix>=j)&(ix<j+size)]-j])
 assert task.wait()==0 and sha.hexdigest()==Path('ranges.txt').read_text().splitlines()[0].split()[-1]
 np.save(C/'utf.npy',np.concatenate(keep))
 print('ok',sha.hexdigest())
if __name__=='__main__':
 import sys
 if 'utf' in sys.argv:utf()
 else:main()
