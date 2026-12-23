from pack import Model
import ctypes as c,time,json,numpy as np,subprocess
from e8 import recover
subprocess.run('g++ -O3 -march=native -std=c++17 -shared -fPIC direct.cc -o direct.so'.split(),check=True)
f=c.CDLL('./direct.so').run
f.argtypes=[c.c_char_p,c.c_size_t,c.c_void_p,c.c_void_p,c.c_int,c.c_int]
def test(b,sh,label):
 m,d=sh
 w=recover(b,sh)
 y=np.zeros(m,'f');x=np.zeros(d,'f')
 def run():assert f(b,len(b),x.ctypes.data,y.ctypes.data,m,d)
 def baseline():np.matmul(w,x,out=y)
 def decode():np.matmul(recover(b,sh),x,out=y)
 cases=[run,baseline,decode]
 delta=[];times=[[],[],[]]
 rng=np.random.default_rng(42)
 for i in range(24):
    x[:]=rng.standard_normal(d);run();ref=w@x
    delta.append(float(np.linalg.norm(y-ref)/np.linalg.norm(ref)))
    for k in rng.permutation(3):
        t=time.perf_counter_ns()
        for j in range(3):cases[k]()
        if i>=3:times[k].append((time.perf_counter_ns()-t)/3000)
 assert max(delta)<1e-5
 return dict(name=label,shape=sh,compressed_bytes=len(b),dense_bytes=w.nbytes,max_error=max(delta),median_us=np.median(times,axis=1).tolist(),times_us=times)
rows=[]
for tag in ['b3','b25']:
 m=Model(70,tag)
 for name in ['gpt_neox.layers.0.mlp.dense_h_to_4h.weight','gpt_neox.embed_in.weight']:
    i,sh,o,n=m.idx[name][0];m.file.seek(o);b=m.file.read(n)
    if b[:1]==b'E':rows.append(test(b[1:],sh,tag+'/'+name))
json.dump(rows,open('speed.json','w'))
for r in rows:print(r['name'],r['median_us'],r['max_error'])
