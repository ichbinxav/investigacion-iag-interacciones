from pathlib import Path
src=Path('kv.py').read_text()
# isolate the first key at slightly increased rate using one signed int8 per channel and one FP16 step
src=src.replace('s=(np.ptp(k,','center=k[1:].min(0);s=(np.ptp(k[1:],').replace('k-k.min(0)','k-center').replace('z=x.copy();','z=x.copy();').replace('b=z@r','offset=k[0]-center;ss=np.float16(np.max(abs(offset))/127);first=np.rint(offset/ss).astype(np.int8);ref=first.astype(float)*ss;b=z@r;b[0]=ref@q[0]').replace('for lam in (-1,0,0.0001,0.001):','for lam in (-1,):').replace('ll=log_softmax(q@(zz*np.frombuffer(wire[-128:],\'<f2\')).T,axis=1)','dec=zz*np.frombuffer(wire[-128:],"<f2");dec[0]=ref;ll=log_softmax(q@dec.T,axis=1);assert len(wire[16:]+first.tobytes()+ss.tobytes())==1970')
for i in [0,4,8,12]:
 exec(src.replace('[:4]',f'[{i}:{i+4}]').replace('kv.csv',f'sink{i}.csv').replace('kv.json',f'sink{i}.json'),{})
