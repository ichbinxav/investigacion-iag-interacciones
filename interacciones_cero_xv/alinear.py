from init import *
from motor import Index
import copy
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
new=Index(W,u);D=W.astype('d')
r={'steps':0,'top3':[0,0],'first':[0,0],'seconds':[0.,0.,0.]}
for name in ['fresh','audit']:
    data=np.load(iv/(name+'.npy'))
    for s in range(0,len(data),8):
        seqs=data[s:s+8];reds=[]
        for seq in seqs:
            red2=copy.copy(red);red2.cache=np.empty_like(red.cache);reds.append(red2)
            for j in range(15):red2.step(seq[j],j)
        ids=seqs[:,15]
        for j in range(32):
            X=np.stack([red2.step(int(i),15+j) for red2,i in zip(reds,ids)])
            ans={}
            for mode in np.roll(np.arange(3),j%3):
                t=time.perf_counter()
                if mode==2:y=new.ask(X)[0][:,:3]
                else:
                    z=X@W.T if mode==0 else X.astype('d')@D.T
                    rows=np.arange(len(X));y=np.empty((len(X),3),'i4')
                    for l in range(3):
                        y[:,l]=z.argmax(1);z[rows,y[:,l]]=-np.inf
                r['seconds'][mode]+=time.perf_counter()-t;ans[mode]=y
            ids=ans[2][:,0];r['steps']+=len(ids)
            for mode in [0,1]:
                r['top3'][mode]+=int(np.any(ans[mode]!=ans[2],axis=1).sum())
                r['first'][mode]+=int(np.sum(ans[mode][:,0]!=ids))
print(r);(base/'alineado.json').write_text(json.dumps(r,indent=2))
