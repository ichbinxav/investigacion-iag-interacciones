import pandas as pd,numpy as np
a=pd.read_csv('integrado.csv')
out=[]
for (name,f),g in a.groupby(['base','fold']):
 n=0;s=np.zeros(3);count=np.zeros(3)
 for _,r in g.iterrows():
  j=n if n<3 else int(np.argmin(s/count))
  c=int(r[['reciente','antiguo','guiado'][j]])
  s[j]+=c;count[j]+=1;n+=1
  out.append([name,f,r['sample'],j,c,int(r[['ocultos_R','ocultos_A','ocultos_G']].iloc[j])])
q=pd.DataFrame(out,columns='base fold sample opcion coste ocultos'.split())
q.to_csv('integrado_auto.csv',index=False)
print(q.sum(numeric_only=True));print(q.opcion.value_counts())
