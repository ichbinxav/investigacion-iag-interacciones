import re; s=open('votos.py').read().split('rng=np.random')[0]; exec(s)
for ab in ((2,4),(2,5)): d,e=med(D,*ab),med(E,*ab); print(ab,'dev',d[:,0].mean(),int(d[:,1].sum()),'exa',e[:,0].mean(),int(e[:,1].sum()),cp(int(e[:,1].sum()),len(E)))
print('V1 con cola 0,025:',cp(33,4855,.025),' V2:',cp(40,4855,.025))
