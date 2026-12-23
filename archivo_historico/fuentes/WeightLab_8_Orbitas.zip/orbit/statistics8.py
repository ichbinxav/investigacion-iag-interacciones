"""Paired percentile intervals. Sample units are windows. Exploratory, without multiplicity adjustment."""
from pathlib import Path
import numpy as np, json, csv
read=lambda p:json.load(open(p))
def write(file,rows):
 with open(file+'.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerows(rows)
def ci(v,nlang=1,ppl=True):
 v=np.array(v).reshape(nlang,-1);K=v.shape[1];rng=np.random.default_rng(8149)
 z=sum(arr[rng.integers(0,K,(30000,K))].mean(1) for arr in v)/nlang
 ans=np.r_[v.mean(),np.quantile(z,[.025,.975])]
 if ppl:ans=np.expm1(ans)*100
 return list(ans)
def main():
 tests=[['model','candidate','ref','tokens','PPL','PPLref','top1','increase_pct','lo95','hi95','delta_nats','lo95','hi95']]
 multi=[['model','mode','language','n','positions','ppl','accuracy','group_loss_per_hit','inside_loss_per_hit','other_nll','ppl_with_continuation_rule','acc_incomplete']]
 for n,base,ref,fix in [(70,'pkg25','safe','utf'),(1000,'mix','ref','utfc')]:
    scores={}; print(n)
    for p in sorted(Path('.').glob(f'{n}_*_new8.json')):
        o=read(p);scores[o['mode']]=o
    for k,o in scores.items():
        for j in [ref,base,'joint']:
            if j not in scores or k==j:continue
            u=scores[j];diff=np.array(o['loss'])-u['loss']
            r=[n,k,j,o['count'],o['ppl'],u['ppl'],o['accuracy'],*ci(diff),*ci(diff,ppl=False)]
            if j==ref or k in ('joint',fix) and j==base:print(k,j,np.round(r[4:10],4))
            tests.append(r)
    langs=list(read('ud_inputs.json'));ud={}
    for p in sorted(Path('.').glob(f'{n}_*_ud.json')):
        o=read(p);tag=o['tag'];ud[tag]=o;K=o['tokens']//8//64
        for i,lang in enumerate(langs+['all']):
            r=slice(i*K,(i+1)*K) if i<8 else slice(None)
            N,G,P,B,A,H=[sum(o[k][r]) for k in ('nll','group','num','within','hits','right')]
            T=o['tokens']//8 if i<8 else o['tokens']
            multi.append([n,tag,lang,T,P,np.exp(N/T),A/T,G/P if P else '',B/P if P else '',(N-G-B)/(T-P),np.exp((N-G)/T),H/P if P else ''])
    for k,v in ud.items():
        for j in (ref,'joint','random','compact','mix','entry'):
            if j not in ud or j==k:continue
            b=ud[j];D=(np.array(v['nll'])-b['nll'])/64
            r=[str(n)+'_ud',k,j,v['tokens'],v['ppl'],b['ppl'],v['acc'],*ci(D,8),*ci(D,8,False)]
            if k==fix:print('UD',k,j,np.round(r[4:13],5))
            tests.append(r)
 write('scores',tests);write('languages',multi)
 results=[['variant','bytes','bits','cal_NMSE','test_NMSE','versus_flat_pct','lo95','hi95','time_s']]
 base=read('larger/first_plain2.5.json')
 for p in sorted(Path('larger').glob('first*json')):
    r=read(p);a,b=[np.array(t['SSE'])[16:] for t in (r,base)]
    ix=np.random.default_rng(8149).integers(0,16,(30000,16))
    diff=100*(a[ix].sum(1)/b[ix].sum(1)-1)
    results.append([p.stem,r['bytes'],r['bpw'],r['cal'],r['test'],100*(a.sum()/b.sum()-1),*np.quantile(diff,[.025,.975]),r['seconds']])
 write('layer7',results)
if __name__=='__main__':main()
