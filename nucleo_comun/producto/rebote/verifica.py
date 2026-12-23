# Los avisos de matmul: ¿son reales? Repite todo con sumas explícitas y compara con resultados.json.
import json,warnings,numpy as np; warnings.filterwarnings('ignore')
src=open('prueba.py').read()
previo=json.load(open('resultados.json'))
src=src.replace("S=Z@W.T+b","S=np.einsum('ij,kj->ik',Z,W,optimize=False)+b; assert np.isfinite(S).all()").replace("W,b=M.coef_,M.intercept_","W,b=M.coef_,M.intercept_; assert np.isfinite(W).all() and M.n_iter_.max()<1000").replace("resultados.json","verificacion.json").replace("    print('semilla'","    0 and print('semilla'").replace("    for a,v in r.items(): print","    for a,v in (): print")
exec(src); print('iguales a resultados.json:',previo==json.load(open('verificacion.json')))
