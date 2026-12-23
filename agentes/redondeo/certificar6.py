"""Para cada fallo de 6 canales, certificado valido para TODO r: periodo N, planes para r=1..N y,
si el fallo se repite, vector y (en N-avos) que demuestra por divisibilidad que r*rho preguntas no bastan."""
import sys;sys.argv=['x','6','/dev/null']
exec(open('generar.py').read().split("if __name__")[0])
import collections
F6=json.load(open('fallos6.json'));sal=[];cu=collections.Counter()
for f in F6:
 Q=[sum(1<<int(c)-1 for c in s) for s in f['Q'].split()];p,q=f['p'],f['q'];ex=f['exceso']
 # peso dual lo mas interior posible: suma de todos los duales optimos con entradas pequenas
 T=np.array(list(it.product(range(5),repeat=6)));A=np.array([[a>>i&1 for a in Q] for i in range(6)]);S=T@A;Dm=S.max(1);ok=(T.sum(1)*q==p*Dm)&(Dm>0)
 t=T[ok].sum(0);t=t//np.gcd.reduce(t);D=int((t@A).max());assert t.sum()*q==p*D
 tight=[k for k in range(len(Q)) if (t@A)[k]==D]
 malos=[r for r in range(1,13) if ex[r-1]]
 if len(malos)==1 and ex[2*malos[0]-1]==0 and all(e==0 for e in ex[malos[0]:]):N=0;y=None;tope=2
 else:
  N=next(N for N in range(1,13) if all(ex[r]==ex[r%N] for r in range(12)) and ex[N-1]==0);tope=N;y=None
  for v in it.product(*[range(N) if t[i] else [0] for i in range(6)]):
   w=np.array(v)@A
   if all(w[k]%N==0 for k in tight) and all((r*sum(v)%N!=0) for r in malos):y=list(v);break
 den=N
 if N and y is None:
  import sympy
  I=sympy.Matrix(A[:,tight].tolist()).inv() # solucion exacta unica: x = r*I*1; una fila de la inversa sirve de y
  for k in range(I.rows):
   den=int(sympy.ilcm(*[v.q for v in I.row(k)]));y=[int(v*den) for v in I.row(k)]
   if all(r*sum(y)%den for r in malos):break
  else:raise SystemExit('sin certificado')
 planes=[plan(Q,f['t'],f['D'],r,-(-r*p//q)+ex[r-1]) for r in range(1,(3 if N==0 else N)+1)]
 cu[p,q,N,y is not None]+=1
 sal.append(dict(Q=Q,p=p,q=q,t=[int(v) for v in t],D=D,N=N,y=y,den=den,malos=[r for r in malos if r<=max(N,1)],planes=planes))
for k,v in cu.items():print('rho=%d/%d periodo %d certificado de divisibilidad %s: %d clases'%(*k,v))
json.dump(sal,open('certificados_fallos6.json','w'),separators=(',',':'))
