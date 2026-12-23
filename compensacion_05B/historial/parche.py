p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib/comp.py';s=open(p).read()
def c(a,b):
 global s;assert s.count(a)==1,a;s=s.replace(a,b)
c(''' n=H.shape[0];G=n//128;X=(H.reshape(n*G,128)@ROT).reshape(n,n).T;return (X.reshape(n*G,128)@ROT).reshape(n,n)''',''' "En el sitio: H <- B^T H B con B = diag de bloques ROT. Memoria extra: un bloque de 128 filas."
 n=H.shape[0]
 for a in range(0,n,128):H[a:a+128]=(H[a:a+128].reshape(n,128)@ROT).reshape(128,n)
 for a in range(0,n,128):H[a:a+128]=ROT.T@H[a:a+128]
 return H''')
i=s.index('def ldl');j=s.index('def cuantiza')
s=s[:i]+'''def ldl(H,amort=.01,propia=False):
 """H (+ amort*media(diag)) = U D U^T, U triangular superior unidad (f4). propia=True: H es una lista [H] que se vacia."""
 H=H.pop() if propia else np.array(H,'f8');d=np.arange(len(H));H[d,d]+=amort*H[d,d].mean()
 F=np.asfortranarray(H[::-1,::-1]);del H
 F=sl.cholesky(F,lower=True,overwrite_a=True,check_finite=False);K=F[::-1,::-1];p=np.diag(K).copy();F/=p[::-1][None,:];return K,p*p
'''+s[j:]
c('''  Hs=np.asarray(H,'f8') if sc is None else np.asarray(H,'f8')/np.outer(sc.astype('f8'),sc.astype('f8'))
  U,D=ldl(rotarH(Hs) if rej else Hs,amort);del Hs''','''  Hs=np.array(H,'f8')
  if sc is not None:v=1/sc.astype('f8');Hs*=v[None,:];Hs*=v[:,None]
  if rej:rotarH(Hs)
  caja=[Hs];del Hs;U,D=ldl(caja,amort,propia=True)''')
i=s.index('def error')
s=s[:i]+'''def error(W,Y,H):
 "tr(E H E^T) / tr(W H W^T), por tandas de filas"
 a=b=0.
 for i in range(0,len(W),512):
  w=np.asarray(W[i:i+512],'f8');e=w-Y[i:i+512]
  for j in range(0,len(H),512):h=np.asarray(H[j:j+512],'f8');a+=float(((e[:,j:j+512]@h)*e).sum());b+=float(((w[:,j:j+512]@h)*w).sum())
 return a/b
'''
open(p,'w').write(s)
