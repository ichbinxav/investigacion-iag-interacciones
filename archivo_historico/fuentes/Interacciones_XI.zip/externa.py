"""Forward replay using fixed brackets from the 2009–2016 Jena series."""
from datos import download
import numpy as np,pandas as pd
def main():
 parts=[]
 for line in open('meteo.sha256'):
  sha,name=line.strip().split()
  p=download(name,'https://weather.bgc-jena.mpg.de/data/'+name,sha)
  df=pd.read_csv(p,encoding='latin1',low_memory=False)
  cols=['rh (%)','VPmax (mbar)','VPact (mbar)']
  d=df[cols].apply(pd.to_numeric,errors='coerce')
  d=d.loc[d.notna().all(axis=1)&(d>=0).all(axis=1)]
  print(name,len(df),len(d),flush=True)
  d=d.copy();d['year']=name[9:13];parts.append(d)
 allx=pd.concat(parts,ignore_index=True)
 rows=[]
 for t,(q,p) in {25:(24958780,25011684),24:(23982820,24000180),22:(21993150,21994713)}.items():
  R=16378
  for year,part in list(allx.groupby('year'))+[('all',allx)]:
   z=np.rint(part['rh (%)'].to_numpy()*100).astype('i8')*np.rint(part['VPmax (mbar)'].to_numpy()*100).astype('i8')
   ask=(z>q-2*R)&(z<p+2*R)
   y=part['VPact (mbar)'].to_numpy()>=t
   out=z>=p+2*R;out[ask]=y[ask]
   simple=z>=t*1000000
   rows.append([t,year,len(part),int(y.sum()),int(ask.sum()),int((out&~y).sum()),int((y&~out).sum()),int((simple&~y).sum()),int((y&~simple).sum())])
 df=pd.DataFrame(rows,columns='threshold year n pos asked fp fn direct_fp direct_fn'.split())
 df.to_csv('externa.csv',index=False)
 print(df[df.year=='all'].to_string(index=False))
if __name__=='__main__':main()

