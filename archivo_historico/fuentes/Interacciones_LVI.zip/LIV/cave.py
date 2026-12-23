"""Reanalysis of the CAVE archive. python cave.py path_to_zips"""
import csv,math,sys,zipfile,io,re,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
def read_cube(file):
    with zipfile.ZipFile(file) as z:
        bands=sorted(n for n in z.namelist() if re.search(r'_\d\d\.png$',n,re.I) and not 'MACOSX' in n)
        assert [int(n[-6:-4]) for n in bands]==list(range(1,32))
        arr=np.stack([np.asarray(Image.open(io.BytesIO(z.read(n)))) for n in bands])
        assert arr.shape==(31,512,512) and arr.dtype==np.uint16
        return arr
def alarm(acquire,order,threshold):
    hits=0
    for t,i in enumerate(order,start=1):
        hits+=int(np.sum(acquire(i)>=threshold*65535)>=2622)
        if hits>=2 or t-hits>=30:return t,hits>=2
    raise RuntimeError()
def trial(acquire,sample):
    # All predictions fixed from 16 bands, 5 separately acquired.
    received=np.stack([acquire(i) for i in range(0,31,2)]).astype(float)/65535
    proposal=.5*(received[1:]+received[:-1])
    verification=np.stack([acquire(2*i+1) for i in sample]).astype(float)/65535
    residual=np.sqrt(np.mean((proposal[sample]-verification)**2,axis=(1,2)))
    return proposal,residual.max()<=0.01
def write(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
if __name__=='__main__':
    rng=np.random.default_rng(52)
    scans=[];decisions=[];checks=[];digest=[]
    for url in Path('urls.txt').read_text().splitlines():
        scene=url.split('/')[-1]
        path=Path(sys.argv[1])/scene
        digest.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+scene)
        if scene=="watercolors_ms.zip": # only archive with 8-bit RGBA bands
            with zipfile.ZipFile(path) as z:
                assert all(z.open(n).read(26)[24:26]==bytes([8,6]) for n in z.namelist() if re.search(r"_\d\d\.png$",n,re.I))
            continue
        cube=read_cube(path)
        # One frozen, independently sampled validation set.
        sample=rng.choice(15,5,replace=False)
        use=[]
        def acquire(i):
            use.append(i)
            return cube[i]
        pred,stop=trial(acquire,sample)
        assert len(set(use))==len(use)==21
        # Evaluation only. Completing reveals the remaining ten measured bands.
        e=np.mean((pred-cube[1::2]/65535.)**2,axis=(1,2))
        bad=sum(e>1.e-4)
        p=math.comb(15-int(bad),5)/math.comb(15,5)
        checks.append(dict(scene=scene,verified_nm=' '.join(map(str,410+20*sample)),bad=bad,p_stop=p,p_bad_stop=p*int(bad>0)))
        e21=e.copy();e21[sample]=0
        for method,cost,err in [('fixed16',16,e),('fixed21',21,e21),('audit',21 if stop else 31,e21 if stop else e21*0),('full',31,e*0)]:
            scans.append(dict(scene=scene,method=method,cost=cost,rmse=np.sqrt(err.sum()/31),worst_band=np.sqrt(err.max()),bad_band=int(err.max()>1e-4),bad_cube=int(err.sum()>31e-4),exact=int(err.sum()==0)))
        for threshold in [.25,.5,.75]:
            for method,order in [('center',sorted(range(31),key=lambda i:abs(i-15))),('up',range(31)),('down',range(30,-1,-1))]:
                use.clear()
                spent,yes=alarm(acquire,order,threshold)
                assert spent==len(use)==len(set(use))
                # Ground truth and oracle comparator used only after prediction
                hits=int((np.sum(cube>=threshold*65535,axis=(1,2))>=2622).sum())
                assert yes==(hits>=2)
                rand=2*32/(hits+1) if yes else 30*32/(32-hits)
                decisions.append(dict(scene=scene,threshold=threshold,method=method,hitbands=hits,positive=int(yes),cost=spent,oracle=2 if yes else 30,random_mean=rand))
    write('reconstruction',scans);write('checks',checks);write('inspection',decisions)
    Path('computed.sha256').write_text('\n'.join(digest)+'\n')
    for method in ['fixed16','fixed21','audit','full']:
        r=[x for x in scans if x['method']==method]
        print(method, {k:sum(x[k] for x in r) for k in ['cost','bad_band','bad_cube','exact']},'RMSE mean',np.mean([x['rmse'] for x in r]))
    print('expected stops',sum(x['p_stop'] for x in checks),'expected errors',sum(x['p_bad_stop'] for x in checks))
    for threshold in [.25,.5,.75]:
        for method in ['center','up','down']:
            r=[x for x in decisions if x['method']==method and x['threshold']==threshold]
            print(threshold,method,{k:sum(x[k] for x in r) for k in ['cost','positive','oracle','random_mean']})
