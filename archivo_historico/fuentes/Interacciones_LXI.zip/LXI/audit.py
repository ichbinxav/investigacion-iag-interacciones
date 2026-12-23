from retrieval import *
rows=pq.read_table(p).to_pylist();ref=rows[:4200]
known={a for r in ref for a in r['context']['title']}
known_q={norm(s['question']) for s in ref}
R=list(map(json.loads,open('pairs.jsonl')))
for a in R:
 assert a['i']>=6200
def check(s,a):
 q,t,d=parts(s);gold=set(s['supporting_facts']['title']);i=a['i']
 def size(ix):return length(q+'\n'+'\n'.join(d[l] for l in ix))
 def hit(ix):return int(gold<={t[j] for j in ix})
 total=size(range(len(d)));sets=a['sets'];new=sets['p995']
 _,r,l=features(q,t,d);cost=[length(x+'\n')-1 for x in d]
 for meth,v in [('lx',l),('bm25',r)]:
    z=length(q);ix=[]
    for j in np.argsort(-v):
        if z+cost[j]<=total//2:ix.append(int(j));z+=cost[j]
    while ix and size(ix)>total//2:ix.pop()
    sets[meth]=ix
 assert len(set(t))==len(t)
 return [i,s['id'],s['type'],int(not(known&set(t))),int(norm(q) in known_q),total,*[v for m in ['bm25','lx','p995','p99','top3'] for v in [hit(sets[m]),size(sets[m])]],len(new),len(gold-set(t[j] for j in new)),int(size(new)>total/2)]
out=pd.DataFrame([check(rows[a['i']],a) for a in R],columns='i id kind fresh duplicate total bm25 bm25_t lx lx_t p995 p995_t p99 p99_t top3 top3_t docs missing overhalf'.split())
out.to_csv('audit.csv',index=False)
for key,d in [('overall',out),('fresh',out[out.fresh==1]),('bridge',out[out.kind=='bridge']),('compare',out[out.kind=='comparison'])]:
 print(key,len(d),d.duplicate.sum(),d.overhalf.sum())
 for m in ['bm25','lx','p995','p99','top3']:
    print(m,d[m].sum(),round(100*(1-d[m+'_t'].sum()/d.total.sum()),2),int((d[m]<d.p995).sum()),int((d[m]>d.p995).sum()))
print(out[out.p995==0].i.tolist())
