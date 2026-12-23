"""Second, distinct channel selected on 2009-16. No labels from newer periods used in fitting."""
from automatico import learn,infer
from leyes import limits
from datos import download
import pandas as pd,numpy as np,csv,sys
def train():
 old=pd.read_csv('../jenaXI.zip',encoding='latin1')
 S=np.random.default_rng(413).choice(len(old),1024,replace=False)
 y0=old['VPact (mbar)'].to_numpy()
 # Original product chosen earlier. Offer a separate group without either input.
 B=old[['p (mbar)','T (degC)','Tpot (K)','Tdew (degC)','wd (deg)']]
 score,name,R,d,gap,sign,key=learn(B,[.01]*5,S,y0[S])
 print('backup',score,name,R,d,gap,sign,key,flush=True)
 assert key=='Tdew (degC)' and sign==1
 z=np.rint(B[key].to_numpy()*100).astype('i8')
 band={}
 for t in (25,24,22):
  y=(y0>=t).astype('i1')
  pred,sel,status=infer(z,R,S,lambda i:y[i],score<=.1)
  q,p=limits(z[sel],y[sel]);assert status=='accepted'
  print(t,q,p,R,'labels',len(sel),'mistakes',int((pred!=y).sum()),flush=True)
  band[t]=(q-2*R,p+2*R)
 return band
def run(archive,band):
 parts=[]
 for line in open(archive+'.sha256'):
  sha,name=line.strip().split()
  p=download(name,'https://weather.bgc-jena.mpg.de/data/'+name,sha)
  df=pd.read_csv(p,encoding='latin1',low_memory=False)
  cols=['rh (%)','VPmax (mbar)','VPact (mbar)','Tdew (degC)']
  d=df[cols].apply(pd.to_numeric,errors='coerce')
  # Missing secondary measurements force an individual query. Do not remove them.
  d=d.loc[d[cols[:3]].notna().all(axis=1)&(d[cols[:3]]>=0).all(axis=1)].copy()
  d['year']=name[10:14] if 'saale' in name else name[9:13]
  d['date']=df.loc[d.index].iloc[:,0]
  print(name,len(df),len(d),flush=True);parts.append(d)
 allx=pd.concat(parts,ignore_index=True);rows=[]
 for t,(q,p) in {25:(24958780,25011684),24:(23982820,24000180),22:(21993150,21994713)}.items():
  R=16378;lo,hi=band[t]
  for year,part in list(allx.groupby('year'))+[('all',allx)]:
   z=np.rint(part['rh (%)'].to_numpy()*100).astype('i8')*np.rint(part['VPmax (mbar)'].to_numpy()*100).astype('i8')
   z2=np.rint(part['Tdew (degC)'].to_numpy()*100)
   y=part['VPact (mbar)'].to_numpy()>=t
   no1=z<=q-2*R;yes1=z>=p+2*R
   no2=(z2<=lo)&(z2>-99900);yes2=(z2>=hi)&(z2<99900)
   row=[t,year,len(part),int(y.sum())]
   for no,yes in [(no1,yes1),(no2,yes2),(no1&no2,yes1&yes2)]:
    ask=~(no|yes);out=yes.copy();out[ask]=y[ask]
    row.extend([int(ask.sum()),int((out&~y).sum()),int((y&~out).sum())])
   rows.append(row)
 df=pd.DataFrame(rows,columns='threshold year n pos q1 fp1 fn1 q2 fp2 fn2 qdual fpdual fndual'.split())
 df.to_csv(archive+'_doble.csv',index=False)
 print(df[df.year=='all'].to_string(index=False))
if __name__=='__main__':
 b=train()
 for archive in (sys.argv[1:] or ['meteo','saale']):run(archive,b)

