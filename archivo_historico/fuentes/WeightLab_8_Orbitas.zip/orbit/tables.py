from statistics8 import ci,read,write,main
from pathlib import Path
import numpy as np
main()
rows=[['corpus','model','variant','reference','n','ppl','ref_ppl','acc','ref_acc','pct','low_pct','up_pct','nats','low_nats','up_nats','acc_diff_pp','lo_pp','hi_pp']]
by_lang=[['corpus','model','variant','language','positions','prefixes','PPL','accuracy_pct','group_nats_per_prefix','within_nats_per_prefix','ordinary_nats','masked_PPL','prefix_accuracy_pct']]
def add(s,n,k,j,T,a,b,loss,group,acc,d):
 r=[s,n,k,j,T,a,b,acc,d,*ci(loss,group),*ci(loss,group,False)]
 if s in ('ud','transfer'):
    r.extend(100*np.array(ci(hits,group,False)))
 rows.append(r)
for n,base,ref in [(70,'pkg25','safe'),(1000,'mix','ref')]:
 for s in ('ud','transfer','new8',f'last{n}'):
    group=8 if s in ('ud','transfer') else 1
    tagcol='tag' if group==8 else 'mode'
    R={}
    for p in sorted(Path('.').glob(f'{n}_*_{s}.json')):
        v=read(p);R[v[tagcol]]=v
    for k,o in R.items():
        if group==8:
            langs=list(read(s+'_inputs.json'))
            K=o['tokens']//8//64
            for i,lang in enumerate(langs+['all']):
                r=slice(i*K,(i+1)*K) if i<8 else slice(None)
                N,G,P,B,A,H=[sum(o[z][r]) for z in ('nll','group','num','within','hits','right')]
                T=o['tokens']//8 if i<8 else o['tokens']
                by_lang.append([s,n,k,lang,T,P,np.exp(N/T),100*A/T,G/P if P else '',B/P if P else '',(N-G-B)/(T-P),np.exp((N-G)/T),100*H/P if P else ''])
        for j in [ref,base,'random','joint','compact','entry']:
            if j not in R or j==k:continue
            u=R[j]
            if group==8:
                loss=(np.array(o['nll'])-u['nll'])/64;hits=(np.array(o['hits'])-u['hits'])/64
                ac='acc';nc='tokens'
            else:loss=np.array(o['loss'])-u['loss'];ac='accuracy';nc='count'
            assert np.isclose(np.exp(loss.mean()),o['ppl']/u['ppl'])
            add(s,n,k,j,o[nc],o['ppl'],u['ppl'],loss,group,o[ac],u[ac])
write('alltests',rows);write('all_languages',by_lang)
s={k:np.array(read(f'70_{k}_ud.json')['nll'])/64 for k in ['utf','compact','entry','exit']}
e=s['utf']-s['entry']-s['exit']+s['compact']
print('interaction',ci(e,8,False))
for s,n,k,j,T,a,b,acc,d,*diff in rows[1:]:
 if k=='straight' and j in ('mix','pkg25','safe','ref') or k=='utfc' and j=='random':
    print(s,n,k,j,T,np.round([a,b,acc,d,*diff[:6]],5))
