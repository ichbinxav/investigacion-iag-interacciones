from datos import data
from leyes import *
import csv,sys
def main(tag):
 a,raw,r,ts=data(tag)
 base,S=prepare(a,r)
 print(tag,len(a),len(S),len(base)*2,flush=True)
 with open(tag+'.csv','w') as f,open(tag+'_detalle.txt','w') as g:
  w=csv.writer(f);w.writerow('data threshold factor n pos candidates seeds viable0 before_fallback reads retained real mandatory unresolved fp fn'.split())
  for m in ([1,10,50] if tag=='Energia' else [1]):
   for t in ts:
    y=(raw>=t).astype('i1')
    pr,idx,models,k,pre,events=classify(a,r,S,lambda i:y[i],m)
    assert len(np.unique(idx))==len(idx)
    valid,mandatory=full(a,r,y,m)
    assert set(valid)<=set(models)
    fp=int(((pr==1)&(y==0)).sum());fn=int(((pr==0)&(y==1)).sum())
    if valid:
     assert not (fp+fn)
     missed=leftover(a,r,y,m,mandatory,valid)
     assert np.isin(np.flatnonzero(mandatory),idx).all()
    if len(idx)<len(y) and m==1:
     hidden=(pr==0);hidden[idx]=False
     if hidden.any():
      j=int(np.argmax(hidden));bad=y.copy();bad[j]=1
      # identical observations for the deterministic learner
      assert not y[j] and not pr[j] and np.array_equal(bad[idx],y[idx])
      print('one ignored case at',j,'would give one more omission',file=g)
    row=[tag,t,m,len(y),int(y.sum()),len(base)*2,len(S),k,pre,len(idx),len(models),len(valid),int(mandatory.sum()) if valid else '',len(missed) if valid else '',fp,fn]
    print(row,models[:5],valid[:5],flush=True);w.writerow(row);f.flush()
    print(row,'survivors',models,'true',valid,'unresolved',missed if valid else '-',events,file=g,flush=True)
    if len(idx)<200000:np.savez_compressed(tag+'_'+str(t)+'_'+str(m)+'.npz',idx=idx,observed=y[idx],predicted_pos=np.flatnonzero(pr),unavoidable=np.flatnonzero(mandatory))
if __name__=='__main__':
 for tag in (sys.argv[1:] or ['Chicago','Jena','Energia','Vuelos']):main(tag)

