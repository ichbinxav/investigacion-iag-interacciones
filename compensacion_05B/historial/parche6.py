p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib/comp.py';s=open(p).read()
a=''' F=np.asfortranarray(H[::-1,::-1]);del H
'''
assert s.count(a)==1
s=s.replace(a,''' n=len(H)
 for i in range(0,n//2,64):                         # invierte filas y columnas en el sitio (n par)
  j=min(i+64,n//2);t=H[i:j].copy();H[i:j]=H[n-j:n-i][::-1,::-1];H[n-j:n-i]=t[::-1,::-1]
 F=H.T;del H                                        # simetrica: la traspuesta es la misma matriz en orden Fortran
''')
open(p,'w').write(s)
