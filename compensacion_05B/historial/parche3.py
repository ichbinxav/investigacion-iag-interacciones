p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib/comp.py';s=open(p).read()
def c(a,b):
 global s;assert s.count(a)==1,a;s=s.replace(a,b)
c('def reconstruye(','''M.decodifica.argtypes=[P,P,L,I,P,P,I]
def decodifica(O,b,sc,modo):
 "Decodificador rapido en C++, solo desde los bytes."
 m,G,k=O.shape;O=np.ascontiguousarray(O);Y=np.empty((m,G*128),'f');rej=modo=='rejilla';lut=np.ascontiguousarray(ref.table(b),'f')
 list(POOL.map(lambda t:M.decodifica(O[t[0]:t[1]].ctypes.data,Y[t[0]:t[1]].ctypes.data,(t[1]-t[0])*G,b,lut.ctypes.data,SIGN.ctypes.data,int(rej)),_trozos(m)))
 if sc is not None:Y/=sc
 return Y
def reconstruye(''')
c('return (reconstruye(O,b,sc,modo),O,sc)','return (decodifica(O,b,sc,modo),O,sc)')
open(p,'w').write(s)
