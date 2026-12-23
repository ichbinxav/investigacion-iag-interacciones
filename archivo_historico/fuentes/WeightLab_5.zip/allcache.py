from pathlib import Path
src=Path('end.py').read_text().replace('def mod(q,k):','def mod(q,k,l):').replace("if mode=='exact':","if mode=='exact' or (mode=='last' and l==5):").replace('(mod(rot(q),rot(h)) if l==5 else rot(h))','mod(rot(q),rot(h),l)').replace("'two','exact'","'two','exact','last'").replace("'end.npy'","'allcache.npy'").replace('for j in [2,1]:','for i in [3,4]:\n for j in [2,1]:').replace(' d=(loss[3]','  d=(loss[i]')
src=src.replace("exec(Path('model.py').read_text()", "exec(Path('model.py').read_text().replace('a[:,:,np.triu_indices','a[:,:,:112]=rot(q)[:,:,:112]@rot(h).swapaxes(-1,-2)/8\\n   a[:,:,np.triu_indices')")
exec(src)
