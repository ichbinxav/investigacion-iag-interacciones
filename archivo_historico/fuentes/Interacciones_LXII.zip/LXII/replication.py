from gen import *
torch.set_num_threads(2)
g=model()
path='replica.jsonl';n=sum(1 for _ in open(path)) if os.path.exists(path) else 0
with open(path,'a') as f:
 for (i,q,d,a),line in itertools.islice(zip(rows(),open('sets.jsonl')),100+n,150):
    j,r=json.loads(line);assert i==j
    order=['full','mix'] if i%2==0 else ['mix','full']
    out={m:g(q,'\n'.join(d[l] for l in r[m])) for m in order}
    f.write(json.dumps([i,a,out])+'\n');f.flush()
