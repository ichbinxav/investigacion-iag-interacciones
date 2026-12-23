import json
L=[json.loads(l) for l in open('juegos.jsonl')]
u=[r for r in L if len(set(r['c']))==1]; v=[r for r in L if len(set(r['c']))>1]
print('juegos iguales/distintos',len(u),len(v))
f=lambda r:(lambda d,q,s:d*(1+q)+min(d,max(0,s-2)))(max(r['k'],r['w']-r['k']+1)-1,(r['n']-r['w'])//(r['w']+1),(r['n']-r['w'])%(r['w']+1))
print('coste igual: formula=V',all(f(r)*r['c'][0]==r['V'] for r in u),'| inf=V',sum(r['inf']==r['V'] for r in u))
print('inf<=V',all(r['inf']<=r['V'] for r in v),'| inf==V',sum(r['inf']==r['V'] for r in v),'| V<=bloq',sum(r['V']<=r['bloq'] for r in v))
z=[r for r in v if r['n']==r['w']]; print('n=w: inf==V',sum(r['inf']==r['V'] for r in z),'de',len(z))
print('dual',all(r['dual_ok'] for r in L),'| max razon/(max(k,m))',max(r['razon']/max(r['k'],r['w']-r['k']+1) for r in L))
for a in('inf','bloq','pre','der'): q=[r[a]/r['V'] for r in v]; print(a,'/V media,max,min',sum(q)/len(q),max(q),min(q))
print('der<=bloq',sum(r['der']<=r['bloq'] for r in v),'| pre<der',sum(r['pre']<r['der'] for r in v),'| pre==V',sum(r['pre']==r['V'] for r in v))
for r in [r for r in v if r['V']>r['bloq']][:6]: print('V>bloq',r)
for r in [r for r in v if r['inf']<r['V']][:4]: print('inf<V',r)
