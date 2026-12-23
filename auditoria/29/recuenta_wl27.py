"""Rehace el veredicto de WL27 desde los datos guardados y le anade lo que faltaba. Uso: recuenta_wl27.py RAIZ"""
import json,sys,numpy as np
from math import comb
R=sys.argv[1]+'/wl27_prueba/'; J=json.load(open(R+'nuevos.json')); T=np.load(R+'nuevos.npy'); r=np.load(R+'resultados_nuevos.npz'); L=np.array([x['idioma'] for x in J]); G=json.load(open(R+'resumen_nuevos.json'))
# grupos: textos del mismo idioma que comparten mas de 20 tiras de 8 fichas
S=[{t[k:k+8].tobytes() for k in range(506)} for t in T]; p=list(range(400))
def f(i):
    while p[i]!=i: i=p[i]
    return i
for i in range(400):
    for j in range(i): 
        if L[i]==L[j] and len(S[i]&S[j])>20: p[f(i)]=f(j)
g=np.array([f(i) for i in range(400)]); M={k:r['nll_'+k].astype('d').mean(1) for k in('fp16','wl27','int4','q5k')}; pc=lambda x:100*np.expm1(x)
def ic(d,g,a,s=7):
    u,v=np.unique(g,return_inverse=True); k=len(u); su=np.bincount(v,d); n=np.bincount(v); i=np.random.default_rng(s).integers(0,k,(20000,k)); b=su[i].sum(1)/n[i].sum(1); return pc(d.mean()),*pc(np.quantile(b,[a/2,1-a/2]))
print('idioma  comparacion      publicado               | por grupos de textos parecidos, 95 %  | y corregido por 6 idiomas')
for l in('en','es','zh','ko','ar','hi'):
    m=L==l
    for x,y in(('wl27','fp16'),('wl27','q5k'),('wl27','int4')):
        d=M[x][m]-M[y][m]; o=G[l]['wl27']['cambio'] if y=='fp16' else G[l][x+'-'+y]; z=ic(d,np.arange(m.sum()),.05); assert abs(z[0]-o[0])<1e-6
        print(l,len(set(g[m])),'grupos',f'{x}-{y:5s}','%+.2f [%+.2f, %+.2f]'%tuple(o),'| %+.2f [%+.2f, %+.2f]'%ic(d,g[m],.05),'| [%+.2f, %+.2f]'%ic(d,g[m],.05/6)[1:])
print('\nMedia de los seis idiomas, mismo peso:')
for y in('fp16','q5k','int4'):
    q=[M['wl27'][L==l]-M[y][L==l] for l in('en','es','zh','ko','ar','hi')]; h=np.random.default_rng(7); b=[]
    for l,d in zip(('en','es','zh','ko','ar','hi'),q):
        u,v=np.unique(g[L==l],return_inverse=True); su,n=np.bincount(v,d),np.bincount(v); i=h.integers(0,len(u),(20000,len(u))); b.append(su[i].sum(1)/n[i].sum(1))
    print('  wl27 -',y,'%+.2f'%pc(np.mean([d.mean() for d in q])),'[%+.2f, %+.2f]'%tuple(pc(np.quantile(np.mean(b,0),[.025,.975]))))
def mc(a,b): n=a+b; k=min(a,b); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n)
print('\nAciertos frente al original (McNemar exacta, supone fichas independientes):')
for l in('en','es','zh','ko','ar','hi'):
    m=L==l; o=r['ok_fp16'][m]; print(' ',l,{k:(int((o&~r['ok_'+k][m]).sum()),int((~o&r['ok_'+k][m]).sum()),round(mc(int((o&~r['ok_'+k][m]).sum()),int((~o&r['ok_'+k][m]).sum())),4)) for k in('wl27','q5k')})
d=pc(M['wl27']-M['fp16']); e=pc(M['int4']-M['fp16']); print('\npeor documento, ingles: wl27 %.2f int4 %.2f | todos: wl27 %.2f'%(d[L=='en'].max(),e[L=='en'].max(),d.max()))
print('\nMEMORIA: teorico y medido, en MB'); B=dict(fp16=1089994752,wl27=366189136,int4=152064*1848)
for q in map(json.loads,open(R+'servir.jsonl').read().split('\n')[:3]): 
    b=B[q['modo']]+(0 if q['modo']=='fp16' else 152064*4); print(' ',q['modo'],'bytes que hacen falta',round(b/1e6,1),'medido',q['MB_salida'],'sobra',round(q['MB_salida']-b/1e6,1),'| en bloques de 16 MiB:',round(q['MB_salida']*1e6/2**24,3),'| controlador',q['B1']['MB_controlador'])
