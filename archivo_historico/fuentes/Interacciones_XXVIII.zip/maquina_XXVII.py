from banco_XXVII import ordenes,medir,np,pd,Path

def certificado(n,obs,k):
 if k not in (1,2) or n<16:raise ValueError('Dominio fuera de protocolo')
 if any(i<0 or i>=n or v not in (0,1) for i,v in obs.items()):raise ValueError('Lectura incorrecta')
 out=[]
 for w in ([16,32,64] if k==1 else [16]):
  for a in range(n-w+1):
   pos=[];neg=[]
   for i in range(a,a+w):
    if i in obs:(pos if obs[i] else neg).append(i)
   if len(pos)>=k:out.append((a,w,True,pos[:k]))
   elif len(neg)>=w-k+1:out.append((a,w,False,neg[:w-k+1]))
   else:raise ValueError('Certificado insuficiente')
 return out
class Selector:
 def __init__(self,k=1):
  self.k=k;self.score=np.zeros(6)
 def resolver(self,auxiliar,leer):
  n=len(auxiliar);orders=ordenes(np.asarray(auxiliar,float))
  j=int(self.score.argmin())
  obs=medir(n,leer,orders[j],self.k)
  answers=certificado(n,obs,self.k)
  self.score+=np.array([len(medir(n,lambda i:obs.get(i,0),o,self.k)) for o in orders])
  return j,obs,answers
if __name__=='__main__':
 t=pd.read_csv('historial.csv');total=0
 for (name,k),f in t.groupby(['base','k']):
  data=np.load('datos/'+name+'.npz');x=data['x'];y=data['y']
  model=Selector(k)
  for b,j,c in f[['bloque','politica','consultas']].values:
   sl=slice(128*b,128*(b+1))
   calls=[]
   def read(i):calls.append(i);return int(y[128*b+i])
   p,m,certs=model.resolver(x[sl],read)
   assert p==j and c==len(calls)==len(set(calls))
   for a,w,r,proof in certs:
    assert len(set(proof))==len(proof)==(k if r else w-k+1)
    assert all(a<=i<a+w and m[i]==r for i in proof)
    assert r==(sum(y[sl][a:a+w])>=k)
   total+=len(certs)
 print(total,'decisiones verificadas')
