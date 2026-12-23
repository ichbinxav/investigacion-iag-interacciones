import espectro as es
from espectro import np,pd,io,KFold
from zipfile import ZipFile
def sets():
 d=io.loadmat('corn.mat',simplify_cells=True)
 for fold,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=21).split(np.arange(80))):
  for key in ['m5','mp5','mp6']:
   X=d[key+'spec']['data']
   yield 'Corn',key,fold,X[tr],X[te],te
 for name in ['Coffee','Meat','Beef']:
  with ZipFile('raw/'+name.lower()+'.zip') as z:
   a,b=[np.loadtxt(z.open(name+'_'+t+'.txt'))[:,1:] for t in ['TRAIN','TEST']]
   yield name,name,0,a,b,np.arange(len(b))
def run():
 rows=[];stress=[];pars=[]
 for name,sensor,f,tr,te,ids in sets():
  n=tr.shape[1];es.A=np.linspace(0,n-1,8,dtype=int);A=es.A;es.pool=np.setdiff1d(np.arange(n),A)
  nc=19 if len(tr)>=50 else 9
  ix=np.random.default_rng(25+f).permutation(len(tr))
  train=tr[ix[nc:]];cal=tr[ix[:nc]]
  mu,sd,th,B,E,L,_=es.fit(train)
  E=np.maximum(E,1e-10);E[A]=0;L=np.maximum(L,1e-10)
  def score(r):
   return max((abs(r[es.pool])/E[es.pool]).max(),(abs(np.diff(r))/L).max())
  scores=[];ks=[]
  for w in (cal-mu)/sd:
   hat=w[A]@B;hat[A]=w[A]
   seq=es.order(hat,th,E)
   scores.append(score(w-hat));ks.append(es.kmin(((w>=th)!=(hat>=th))[seq]))
  scale=max(scores);k=max(ks)
  amp,s=es.envelope(E*scale,L*scale)
  pars.append([name,sensor,f,n,len(train),len(cal),len(te),scale,k])
  for idx,w in zip(ids,(te-mu)/sd):
   for pol in ['completo','solo_k','fijo','cercania','amplitud','mitad','orden_k','ganancia','XXV']:
    obs={}
    def read(j):
     if j not in obs:obs[j]=w[j]
     return obs[j]
    anchor=np.array([read(i) for i in A]);hat=anchor@B;hat[A]=anchor
    t=th-hat;seq=es.order(hat,th,E)
    pred=(hat>=th);abort=False
    if pol=='fijo' or pol=='completo':
     for j in (np.flatnonzero(abs(t)<=E*scale) if pol=='fijo' else es.pool):pred[j]=read(j)>=th[j]
    elif pol=='solo_k':
     correct=0
     for j in seq:
      if correct>k:break
      b=read(j)>=th[j];correct+=int(b==pred[j]);pred[j]=b
    else:pred,abort=es.active(pol,read,hat,t,amp,s,seq,k)
    true=w>=th;r=w-hat
    compatible=score(r)<=scale+1e-10
    real=es.kmin((true!=(hat>=th))[seq]);estimated=es.kmin((pred!=(hat>=th))[seq])
    fn=int((true&~pred).sum());fp=int((~true&pred).sum())
    if compatible and pol!='solo_k':assert fn+fp==0
    rows.append([name,sensor,f,idx,n,pol,len(obs),fn,fp,int(abort),int(compatible),k,real,estimated,int(real>k),int(estimated>k),int(true.sum()),int((true!=(hat>=th)).sum())])
    if pol=='XXV' and len(obs)<n and not fn+fp:
     # An unobserved, deliberately changed channel. All queried answers stay the same.
     j=next(j for j in seq[::-1] if j not in obs)
     bad=w.copy();bad[j]=th[j]+(-.01 if true[j] else .01)
     assert score(bad-hat)>scale-1e-8
     calls={}
     def again(i):
      calls[i]=bad[i];return bad[i]
     for i in A:again(i)
     alt,_=es.active(pol,again,hat,t,amp,s,seq,k)
     assert set(calls)==set(obs) and np.array_equal(alt,pred) and alt[j]!=(bad[j]>=th[j])
     kbad=es.kmin(((bad>=th)!=(hat>=th))[seq])
     stress.append([name,sensor,f,idx,j,k,kbad,estimated,int(kbad>k and estimated<=k)])
  print('evaluado',pars[-1],flush=True)
 g=pd.DataFrame(rows,columns='base equipo pliegue muestra n metodo canales FN FP completo compatible k_aprendido k_real k_estimado fallo alarma positivos inicial'.split())
 g.to_csv('calibrado.csv',index=False)
 g['detectado']=g.fallo*g.alarma;g['k_correcto']=(g.k_real==g.k_estimado).astype(int)
 z=g.groupby(['base','metodo'])['n canales FN FP completo compatible fallo detectado alarma k_correcto positivos inicial'.split()].sum().reset_index()
 z.to_csv('resumen_calibrado.csv',index=False)
 print(z[z.metodo.isin(['XXV','fijo','solo_k'])].to_string(index=False),flush=True)
 pd.DataFrame(stress,columns='base equipo pliegue muestra cambio k k_adverso estimado violacion_silenciosa'.split()).to_csv('estres.csv',index=False)
 pd.DataFrame(pars,columns='base equipo pliegue n ajuste calibracion prueba escala k'.split()).to_csv('margenes.csv',index=False)
if __name__=='__main__':run()
