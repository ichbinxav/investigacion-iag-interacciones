# Cruza vectores_05B con compensacion_05B en las MISMAS 512 ventanas (solo datos guardados). Uso: cruza.py RAIZ
import json,sys,numpy as np
R=sys.argv[1];V=R+'/vectores_05B/';K=R+'/compensacion_05B/'
v=np.load(V+'datos/vent_dev_152_512.npy').astype('i8');e=np.load(K+'ids_examen.npy').astype('i8')
print('mismas ventanas',e.shape,bool((e[:512]==v).all()))
A=lambda k:np.array(json.load(open(V+f'out/ppl_dev_152_512_{k}.json'))['nll'])
def B(k):
    x=np.load(K+f'resultados/sellado/{k}.npy');x=x[:512];return x.mean(1) if x.ndim>1 else x
g=np.random.default_rng(3);ix=g.integers(0,512,(20000,512))
st=g.integers(0,512,(20000,16));ib=((st[:,:,None]+np.arange(32))%512).reshape(20000,512)
def c(n,a,b):
    d=a-b;f=lambda q:'[%.1f; %.1f]'%tuple(100*(np.exp(q)-1));q=lambda i:np.quantile(d[i].mean(1),[.025,.975])
    print(f'{n:52s} {100*(np.exp(d.mean())-1):+6.2f} %  ventanas {f(q(ix))}  bloques de 32 {f(q(ib))}  mejor {(d<0).sum()}/512  PPL {np.exp(a.mean()):.2f} / {np.exp(b.mean()):.2f}')
c('original (CPU aqui) / original (MPS alli)',A('original'),B('orig'))
for b in '23':
    c(f'{b}b codec (aqui) / codec (alli): dos realizaciones',A('codec_b'+b),B('codec'+b))
    c(f'{b}b codec 4 est. escala buena / codec 4 est.',B('codecq'+b),B('codec'+b))
    for r in ('rej64','rej256'):c(f'{b}b {r} (escala vieja) / codec 4 est. escala buena',A(f'{r}_b{b}'),B('codecq'+b))
    for r in ('rej64','rej256'):c(f'{b}b {r} (escala vieja) / 4 est. compensado',A(f'{r}_b{b}'),B('comp'+b))
