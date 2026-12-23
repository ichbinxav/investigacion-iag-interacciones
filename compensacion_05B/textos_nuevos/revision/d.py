import sys,time,resource,numpy as np,os
sys.path[:0]=['/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos',"/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/estados64",'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib','/private/tmp/claude-501/s/042050857586/scratchpad/codec']
sys.dont_write_bytecode=True
import q as Q,comp,comp64 as K,gptqf as F,weights
C='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/capt/';st=weights.ST(weights.BASE)
i,m=sys.argv[1].split(':');bits=[int(x) for x in sys.argv[2].split(',')];W=np.ascontiguousarray(st.get(f'model.layers.{i}.{m}.weight'),'f');nf=int(sys.argv[3]) if len(sys.argv)>3 else 384
W=W[np.linspace(0,len(W)-1,min(nf,len(W))).astype(int)];Hc,Hr=[np.load(f'{C}{i}_{m}_{z}.npy') for z in('cal','res')]
def sinrot(W,b,H):
    "rejilla de 64 estados sobre pesos SIN rotar"
    T=K.TB[f'b{b}_v6'];U,D=Q.factor(H);m,n=W.shape;E=np.zeros((m,n),'f');Y=np.empty((m,n),'f');import scipy.linalg as sl
    for a in range(0,n,128):
        z=a+128;Ug=np.ascontiguousarray(U[a:z,a:z]);X=W[:,a:z].copy()
        if a:X+=E[:,:a]@sl.solve_triangular(Ug.T,U[:a,a:z].T,lower=True,unit_diagonal=True).T.astype('f')
        X=np.ascontiguousarray(X,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1');Dg=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
        K.L.rejillaS(X.ctypes.data,r.ctypes.data,m,b,6,Ug.ctypes.data,Dg.ctypes.data,T.ctypes.data,o.ctypes.data,3);Y[:,a:z]=r;E[:,a:z]=W[:,a:z]-r
    return Y
print(i,m,W.shape,'max/mediana diag H %.1f'%(np.diag(Hc).max()/np.median(np.diag(Hc))))
for b in bits:
    A=[('propio sim g128',b+.125,lambda:Q.gptq(W,Hc,b)),
       ('gptqf (suyo, corte)',b+.1875,lambda:F.cuantiza(W,b,Hc,pesos='corte')[0]),
       ('mio asim+orden g128',b+.1875,lambda:Q.gptq(W,Hc,b,asim=True,orden=True)),
       ('mio asim+orden g32',b+.625,lambda:Q.gptq(W,Hc,b,g=32,asim=True,orden=True)),
       ('Had+sim g128',b+.125,lambda:Q.gptq(W,Hc,b,rot=True)),
       ('Had+sim+orden g128',b+.125,lambda:Q.gptq(W,Hc,b,rot=True,orden=True)),
       ('Had+asim+orden g128',b+.1875,lambda:Q.gptq(W,Hc,b,rot=True,asim=True,orden=True)),
       ('Had+tabla gauss escalar',b+.125,lambda:Q.gptq(W,Hc,b,rot=True,tabla=Q.gaussiana(b))),
       ('Had+tabla gauss+orden',b+.125,lambda:Q.gptq(W,Hc,b,rot=True,tabla=Q.gaussiana(b),orden=True)),
       ('rejilla 64 SIN Had',b+.125,lambda:sinrot(W,b,Hc)),
       ('compn 4 est.',b+.125,lambda:comp.cuantiza(W,b,H=Hc)[0]),
       ('comps 64 est.',b+.125,lambda:K.cuantiza(W,b,Hc)[0])]
    r={}
    for n,bp,f in A:t=time.time();Y=f();r[n]=(bp,Q.err(W,Y,Hr),Q.err(W,Y,Hc),time.time()-t)
    g=r['gptqf (suyo, corte)'][1]
    for n,(bp,e,ec,t) in r.items():print(f'{b}b {n:26s} {bp:.3f} bpw reservado {e:.6f} ({e/g:.3f} de gptqf) cal {ec:.6f} {t:.1f}s')
print('MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>>20)
