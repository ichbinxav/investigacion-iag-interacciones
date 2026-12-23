from model import *
def fulltab(num,ds):
 m=Model(num,'g4');orig=Model(num,'fp')
 fn=m.stream
 m.stream=lambda k:orig.stream(k) if 'embed' in k else fn(k)
 m.mode='g4float';m.bytes+=sum(int(np.prod(sh))*2-n for k in m.idx if 'embed' in k for i,sh,o,n in m.idx[k])
 ids=np.load(ds+'.npy');a=[m.eval(t) for t in np.array_split(ids,3)]
 r=a[0].copy();r['loss']=sum([v['loss'] for v in a],[]);r['accuracy']=np.mean([v['accuracy'] for v in a]);r['count']=len(ids)*128;r['ppl']=np.exp(np.mean(r['loss']));r['seconds']=sum(v['seconds'] for v in a)
 json.dump(r,open(f'{num}_g4float_{ds}.json','w'));print(num,r['ppl'],flush=True)
if __name__=='__main__':fulltab(int(sys.argv[1]),'test')
