"""Exploratory policy selection on 400 calibration words, evaluate once on 1,600 held out."""
import pandas as pd,numpy as np
x=pd.read_csv('sentiment_individual.csv');cal=x.iloc[:400];test=x.iloc[400:]
# Each trial starts with zero-shot. Escalate to short if low confidence, then full if low confidence.
# Inputs include actual model prompt+word; a one-token output is charged per call.
def replay(a,t0,t1):
 m0=np.abs(a.zero_margin.to_numpy());m1=np.abs(a.short_margin.to_numpy())
 r1=m0<=t0;r2=r1&(m1<=t1)
 pred=np.where(r2,a.full,np.where(r1,a.short,a.zero));cost=21+45*r1+117*r2
 loses=((a.full==a.gold)&(pred!=a.gold)).sum()
 hits=(pred==a.gold).sum()
 return int(loses),int(hits),int(cost.sum()),int(r1.sum()),int(r2.sum())
grid=lambda a:np.r_[-1,np.quantile(np.abs(a),np.linspace(0,1,81)),np.inf]
best=None
for t0 in grid(cal.zero_margin):
 for t1 in grid(cal.short_margin):
  r=replay(cal,t0,t1)
  if r[0]==0 and (best is None or (r[2],-r[1])<(best[0][2],-best[0][1])):best=r,t0,t1
print('fit',best)
for n,a in [('cal',cal),('test',test)]:
 r=replay(a,best[1],best[2])
 print(n,r,'saving',1-r[2]/(117*len(a)))
# Oracle diagnostic after evaluation: best threshold retaining all full-correct cases for two-stage.
b=test[(test.full==test.gold)&(test.short!=test.gold)];t=b.short_margin.abs().max()
retry=(test.short_margin.abs()<=t).sum()
print('retrospective short -> full threshold',t,'retry',retry,'saving upper at zero losses in this family',1-(45*len(test)+117*retry)/(117*len(test)))
