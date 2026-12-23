"""Hypothetical USD. Never add API charges to local generation CPU."""
from report import read,csv
def api(inputs,outputs,compute,*,p=2,o=8,hour=1,cache=0,discount=.9,extra=0):
 if min(inputs,outputs,compute,p,o,hour,extra)<0 or not 0<=cache<=1 or not 0<=discount<=1:raise ValueError('cost')
 return p*inputs*(1-cache*discount)/1e6+o*outputs/1e6+hour*compute/3600+extra
def run():
 d=read('quality')
 with open('sensitivity.csv','w') as f:
    w=csv.writer(f);w.writerow('method N p_in p_out cache_full cache_method retries per_loss baseline candidate saving_USD'.split())
    for method in ['mix','ll2']:
        a={r['i']:r for r in d if r['method']==method}
        b={r['i']:r for r in d if r['method']=='full' and r['i'] in a}
        lost=[i for i in a if b[i]['em']=='1' and a[i]['em']=='0']
        def sums(rows,k):return sum(float(r[k]) for r in rows.values())
        print(method,'n',len(a),'input',sums(a,'tokens'),'output',sums(a,'out'),'cpu',sums(a,'total_cpu'),'lost',lost)
        for p in [.1,2,10]:
            for cb,ca in [(0,0),(.5,0),(.8,0),(.8,.8)]:
                base=api(sums(b,'tokens'),sums(b,'out'),0,p=p,o=4*p,cache=cb)
                sel=api(sums(a,'tokens'),sums(a,'out'),sums(a,'selector_cpu'),p=p,o=4*p,cache=ca)
                for retry in [0,.05,.2]:
                    for penalty in [0,.01,1]:
                        cost=sel+retry*base+penalty*len(lost)
                        w.writerow([method,len(a),p,4*p,cb,ca,retry,penalty,base,cost,base-cost])
                        if p==2 and cb==0 and retry==0 and penalty==0:print('illustration',base,cost,base-cost,'break_even_penalty',(base-cost)/max(1,len(lost)))
if __name__=='__main__':run()
