from fast import *
def batch(num,choice,which):
 m=version(num,choice)
 name=num+'_'+choice+'_'+which
 jpath=Path(name+'.json')
 meta=size(m)
 print(name,meta,flush=True)
 t=np.load('extra.npy' if which=='extra' else 'ud9.npy' if which=='ud' else 'test7.npy' if num=='b' else 'test.npy')
 n,L=t.shape
 ih=hashlib.sha256(t.tobytes()).hexdigest()
 f=OUT/(name+'.npz');now=time.monotonic();start=0
 if f.exists():
    with np.load(f) as z:
        assert str(z['sha'])==meta['sha256'] and str(z['input_sha'])==ih
        x=z['x'];start=int(z['i'])
 else:x=m.emb(t.ravel())
 for i in range(start,m.cfg['num_hidden_layers']):
    if num=='b' and down(i) in m.patch:
        fastlayer(m,i,x,L,len(x))
    else:layer(m,i,x,L,len(x))
    if i%4==3:
        print(i+1,round(time.monotonic()-now,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
        np.savez(f.with_suffix('.next.npz'),x=x,i=i+1,input_sha=ih,sha=meta['sha256'])
        f.with_suffix('.next.npz').replace(f)
 y=norm(x,m.get('model.norm.weight'),m.cfg['rms_norm_eps']);del x
 r=metrics(m,t,y)
 r.update(seconds=time.monotonic()-now,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,start=start)
 print(name,r['ppl'],r['acc'],r['seconds'],flush=True)
 meta[which]=r
 jpath.write_text(json.dumps(meta))
if __name__=='__main__':batch(*sys.argv[1:])
