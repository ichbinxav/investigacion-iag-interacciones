from retrieval import *
from bert32 import Bert
import string,collections
def normalize(x):
 return re.sub(r'\b(a|an|the)\b',' ',''.join(' ' if c in string.punctuation else c for c in x.lower())).split()
def grade(x,y):
 a,b=normalize(x),normalize(y)
 if (a in [['yes'],['no']] or b in [['yes'],['no']]) and a!=b:return 0,0
 common=sum((collections.Counter(a)&collections.Counter(b)).values())
 return int(a==b),2*common/max(1,len(a)+len(b))
def go():
 rows=pq.read_table(p).slice(6200,100).to_pylist()
 for name in ['deepset','microsoft']:
    model=Bert(name)
    with open('pdqa.jsonl' if name=='deepset' else 'pdll.jsonl','w') as f:
        for i,s in enumerate(rows):
            q,t,d=parts(s);start=time.perf_counter();z=model.encode(q,d)
            f.write(json.dumps([i+6200,z,time.perf_counter()-start])+'\n');f.flush()
    del model
def report():
 ds=pq.read_table("../hp4.parquet").to_pylist()
 with open('preader.csv','w') as f:
    w=csv.writer(f);w.writerow('i method tokens docs evidence em f1 pred answer read_ms selection_ms'.split())
    for line,qa,ll in zip(open('pairs.jsonl'),open('pdqa.jsonl'),open('pdll.jsonl')):
        p=json.loads(line);i=p['i'];j,res,ms=json.loads(qa);k,v,llms=json.loads(ll)
        assert i==j==k
        s=ds[i];q,t,d=parts(s)
        def size(ix):return length(q+'\n'+'\n'.join(d[j] for j in ix))
        budget=size(range(len(d)))//2;u=[]
        for j in np.argsort(-np.array(v)):
            if size(u+[j])<=budget:u.append(int(j))
        p['sets']['ll2_doc']=u
        for method,a in p['sets'].items():
            pred=max((res[l] for l in a),default=[0,''])[1]
            em,f1=grade(pred,s['answer'])
            w.writerow([i,method,size(a),len(a),int(set(s['supporting_facts']['title'])<={t[b] for b in a}),em,f1,pred,s['answer'],ms*1000,llms*1000 if method=='ll2_doc' else ''])
 a=pd.read_csv('preader.csv');print(a.groupby('method')[['tokens','docs','evidence','em','f1']].sum())
if __name__=='__main__':go();report()
