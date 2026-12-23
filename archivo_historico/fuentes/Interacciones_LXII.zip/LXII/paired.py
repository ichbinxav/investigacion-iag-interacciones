from report import *
from scipy.stats import beta
def analyze():
 g=list(map(json.loads,open('gen.jsonl')))
 r=list(map(json.loads,open('replica.jsonl')))
 assert len(g)==100 and len(r)==50 and [i for i,*_ in g+r]==list(range(5500,5650))
 costs={int(z['i']):float(z['cpu']) for z in read('sdk')}
 hit={int(z['i']):int(z['hit']) for z in read('test') if z['method']=='mix'}
 acc=[]
 for i,a,p in g+r:
    u,v=p['full'],p['mix'];b,c=grade(u[0],a);d,e=grade(v[0],a)
    acc.append(dict(i=i,gold=a,full=u[0],mix=v[0],EM0=b,EM1=d,F0=c,F1=e,tokens0=u[1],tokens1=v[1],out0=u[2],out1=v[2],cpu0=u[4],cpu1=v[4]+costs[i],selector=costs[i],support=hit[i]))
 with open('paired.csv','w') as f:
    w=csv.DictWriter(f,acc[0].keys());w.writeheader();w.writerows(acc)
 for s in [acc[:100],acc[100:],acc]:
    def a(k):return np.array([v[k] for v in s])
    def saved(k):return 100*(1-a(k+'1').sum()/a(k+'0').sum())
    print('n',len(s),'support',a('support').sum(),'input',a('tokens0').sum(),a('tokens1').sum(),'saved',saved('tokens'),'output',a('out0').sum(),a('out1').sum(),'total saved',100*(1-(a('tokens1')+a('out1')).sum()/(a('tokens0')+a('out0')).sum()))
    print('EM',a('EM0').sum(),a('EM1').sum(),'F1',a('F0').mean(),a('F1').mean())
    D=a('EM1')-a('EM0');w=int(sum(D>0));l=int(sum(D<0))
    print('wins losses',w,l,'McNemar',binomtest(w,l+w).pvalue if w+l else 1,'upper one-sided loss',beta.ppf(.95,l+1,len(s)-l),'CI EM bootstrap',np.quantile(np.random.default_rng(62).choice(D,(10000,len(s))).mean(1),[.025,.975]))
    print('cpu',a('cpu0').sum(),a('cpu1').sum(),saved('cpu'),'selector',a('selector').sum())
    for rate in [0,.5,.8]:
        cost0=(2*a('tokens0').sum()*(1-.9*rate)+8*a('out0').sum())/1e6
        cost1=(2*a('tokens1').sum()+8*a('out1').sum())/1e6+a('selector').sum()/3600
        print('cache initial',rate,'base',cost0,'mix',cost1,'delta',cost0-cost1)
    for v in s:
        if v['EM0']>v['EM1']:print('lost',v['i'],v['gold'],v['mix'],v['support'])
if __name__=='__main__':analyze()
