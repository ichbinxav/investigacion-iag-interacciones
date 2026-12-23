from repair import *
for n,base,rmax,mode in [(1000,'mix',128,'fp'),(410,'tail',64,'nf'),(410,'tail',64,'fp')]:
 z=np.load(f'{n}_{base}_samples{rmax}.npz');r=json.load(open(f'{n}_{base}_final{rmax}.json'));ids=z['ids'][r['cal']+r['dev']:]
 m=Model(n,mode);h=m.hidden(ids);loss,acc=score(m,h,ids)
 v=dict(params=m.total,bytes=m.bytes,rate=8*m.bytes/m.total,loss=loss.mean(1).tolist(),acc=acc.mean(1).tolist())
 json.dump(v,open(f'{n}_{mode}_test.json','w'));print(n,mode,np.exp(loss.mean()),float(acc.mean()),flush=True)
