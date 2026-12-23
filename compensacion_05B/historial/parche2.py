p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib/comp.py';s=open(p).read()
def c(a,b):
 global s;assert s.count(a)==1,a;s=s.replace(a,b)
c('''def escala_col(diagH):''','''def escala_col(diagH,W=None,regla='actual'):''')
c(''' s=np.sqrt(np.asarray(diagH,'f8')+1e-12).astype('f');''',''' # 'actual' = H_ii^(1/2) (proyecto). 'cuarta' = H_ii^(1/4). 'optima' = (H_ii/E_filas w_i^2)^(1/4): minimiza |wS|^2 tr(S^-1 H S^-1),
 # que es el error cuando Hadamard reparte el ruido por igual y este es proporcional a la energia del grupo escalado.
 s=np.sqrt(np.asarray(diagH,'f8')+1e-12).astype('f')
 if regla!='actual':s=np.sqrt(s)
 if regla=='optima':s=s/np.sqrt(np.sqrt(np.square(W,dtype='f8').mean(0)+1e-20)).astype('f')
 ''')
c('refine=3,mse=False):',"refine=3,mse=False,regla='actual'):")
c('sc=None if diagH is None else escala_col(diagH);','sc=None if diagH is None else escala_col(diagH,W,regla);')
open(p,'w').write(s)
