import csv,json,re,string,collections,math
from statistics import mean,median
import numpy as np
from scipy.stats import binomtest
def read(n):
 with open(n+'.csv') as f:return list(csv.DictReader(f))
def norm(x):
 return re.sub(r'\b(a|an|the)\b',' ',''.join(c for c in x.lower() if c not in string.punctuation)).split()
def grade(x,y):
 a,b=norm(x),norm(y);common=sum((collections.Counter(a)&collections.Counter(b)).values())
 if a!=b and (a in [['yes'],['no'],['noanswer']] or b in [['yes'],['no'],['noanswer']]):common=0
 return int(a==b),2*common/max(1,len(a)+len(b))
def summary():
 d=read('test');modes=list(dict.fromkeys(r['method'] for r in d));full=sum(int(r['tokens']) for r in d if r['method']=='full')
 w={m:{int(r['i']):int(r['hit']) for r in d if r['method']==m} for m in modes}
 for m in modes:
    a=[r for r in d if r['method']==m];tokens=sum(int(r['tokens']) for r in a)
    print(m,len(a),sum(w[m].values()),tokens,round(100*(1-tokens/full),3),'dup',sum(int(r['duplicate']) for r in a),'4miss',sum(r['hit']=='0' and r['n']=='4' for r in a))
    if m=='mix':print('extras',sum(int(r['extra']) for r in a),sum(r['extra']!='0' for r in a),'time',sum(float(r['seconds']) for r in a))
    gains=sum(v>w[m][i] for i,v in w['mix'].items() if i in w[m]);loss=sum(v<w[m][i] for i,v in w['mix'].items() if i in w[m])
    if gains+loss:print('paired mix',gains,loss,binomtest(gains,gains+loss).pvalue)
 s=read('sdk');print('sdk',len(s),sum(int(r['hit']) for r in s),sum(float(r['cpu']) for r in s),median(float(r['wall']) for r in s))
 t=read('frozen')
 for m in ['frozen','threshold']:
    a=[r for r in t if r['method']==m];print(m,len(a),sum(int(r['hit']) for r in a),sum(int(r['tokens']) for r in a))
def qa():
 costs={int(r['i']):float(r['cpu']) for r in read('sdk')}
 ll={i:(a,v,t,c) for i,a,v,t,c,_ in map(json.loads,open('official.jsonl'))}
 d=[]
 for i,a,j in map(json.loads,open('gen.jsonl')):
    if i in ll:
        assert a==ll[i][0];j['ll2']=ll[i][1]
    for m,(y,tok,o,t,c) in j.items():
        add=ll[i][3] if m=='ll2' else costs.get(i,0) if m=='mix' else 0
        d.append(dict(i=i,method=m,answer=a,pred=y,em=grade(y,a)[0],f1=grade(y,a)[1],tokens=tok,out=o,gen_cpu=c,selector_cpu=add,total_cpu=c+add))
 with open('quality.csv','w') as f:
    w=csv.DictWriter(f,d[0].keys());w.writeheader();w.writerows(d)
 for data in [d,[r for r in d if r['i'] in ll]]:
    base=[r for r in data if r['method']=='full']
    if not base:continue
    print('n',len(base))
    for m in ['full','mix','matched','doc','ll2']:
        a=[r for r in data if r['method']==m]
        if len(a)!=len(base):continue
        def total(k):return sum(r[k] for r in a)
        def save(k):return round(100*(1-total(k)/sum(r[k] for r in base)),2)
        delta=np.array([v['em']-u['em'] for u,v in zip(base,a)])
        ci=np.quantile(np.random.default_rng(62).choice(delta,(10000,len(a))).mean(1),[.025,.975])
        print(m,total('tokens'),save('tokens'),total('out'),total('em'),round(total('f1')/len(a),4),'wins/losses',sum(delta>0),sum(delta<0),'CI',ci,'cpu',round(total('total_cpu'),2),save('total_cpu'))
if __name__=='__main__':summary();qa()
