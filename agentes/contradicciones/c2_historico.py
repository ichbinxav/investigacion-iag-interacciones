# Historico: Orbitas 10-12, paquete CPU. Semilla 20261223, 100.000 remuestreos por ventana.
import csv,json,sys,numpy as np
from scipy.stats import spearmanr
H=sys.argv[1]+'/'; rng=np.random.default_rng(20261223)
def ic(d,n=100000):
    d=np.asarray(d); b=d[rng.integers(0,len(d),(n,len(d)))].mean(1); return [round(100*(np.exp(x)-1),3) for x in (d.mean(),*np.quantile(b,[.025,.975]))]
print('--- Orbitas 11: modelos completos entre 2,5 y 3,483 bits')
g=list(csv.DictReader(open(H+'WeightLab_11_Orbitas/grid.csv')))
print([(x['budget'],round(float(x['PPL']),2),round(float(x['pct_vs_GPTQ']),1)) for x in g if 2.5<float(x['bpw'])<3.483])
print('--- Orbitas 12: orden por error local frente a orden por perplejidad')
err=dict(P=3067505698,S=3068685579,G=3101941306,C=3158017973,F=3336898360)
w=list(csv.DictReader(open(H+'WeightLab_12_Orbitas/windows12.csv')))
print({s:sum(x['sample']==s for x in w) for s in ('main','extra')})
tot={}
for s in ('main','extra'):
    W={v:np.array([float(x[v]) for x in w if x['sample']==s]) for v in 'GPTQ F C S P G'.split()}
    nll={v:W[v].mean() for v in err}; tot[s]=W
    print(s,'orden mejor a peor',sorted(nll,key=nll.get),'rho',round(spearmanr([err[v] for v in err],[nll[v] for v in err])[0],3))
    print('  F-GPTQ',ic(W['F']-W['GPTQ']),' F-P',ic(W['F']-W['P']),' F-G',ic(W['F']-W['G']))
j={v:np.r_[tot['main'][v],tot['extra'][v]] for v in tot['main']}
print('juntos rho',round(spearmanr([err[v] for v in err],[j[v].mean() for v in err])[0],3),'F-GPTQ',ic(j['F']-j['GPTQ']),'F-P',ic(j['F']-j['P']))
print('--- Paquete CPU: IQ4_NL (0) frente a IQ4_NL ajustado (2), por ventana')
L={}
for l in open(H+'WeightLab_CPU_4bit/ppl.txt'):
    k,r=l.split(' ',1); L[k]=eval(r,{'__builtins__':{}},{'np':np})['loss']
print('2-0',ic(np.array(L['2'])-L['0']),'mejora en',sum(a<b for a,b in zip(L['2'],L['0'])),'de 8;  K-0',ic(np.array(L['K'])-L['0']))
print('--- Orbitas 10: cancelacion')
b=list(csv.DictReader(open(H+'WeightLab_10_Orbitas/blocks.csv')))
fin={}
for v in ('none','acc','local'):
    r=sorted([x for x in b if x['variant']==v and x['split']=='test'],key=lambda x:int(x['block']))
    d=[float(x['inherited_dot_delta']) for x in r]; e=[float(x['SSE_after']) for x in r]; fin[v]=e[-1]
    print(v,'productos negativos: 28 bloques',sum(a<0 for a in d),'; sin el bloque 0',sum(a<0 for a in d[1:]),'de 27; error baja al cruzar',sum(e[i]<e[i-1] for i in range(1,28)))
print('error final frente a sin corregir: acumulado %.2f%%, incremental %.2f%%'%(100*(fin['acc']/fin['none']-1),100*(fin['local']/fin['none']-1)))
for f in ('windows_main.csv','windows_extra.csv'):
    r=list(csv.DictReader(open(H+'WeightLab_10_Orbitas/'+f))); m=sorted({x['model'] for x in r}); N={k:np.array([float(x['NLL']) for x in r if x['model']==k]) for k in m}
    print(f,{k:round(float(np.exp(v.mean())),3) for k,v in N.items()})
    for a in ('acc','local'):
        if a in N: print('  ',a,'- none',ic(N[a]-N['none']))
    if 'nominal' in N: print('   none - GPTQ',ic(N['none']-N['nominal']),' none - GPTQ con vocabulario E8',ic(N['none']-N['matched']))
