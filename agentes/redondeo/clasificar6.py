"""Los fallos de 6 canales: sucesion del exceso C_r - ceil(r rho) hasta r=R, y elementos minimos y maximos de cada tipo."""
import sys;R=int(sys.argv[1]);sys.argv=['x','6','/dev/null']
exec(open('generar.py').read().split("if __name__")[0])
import collections
B=[r for r in map(json.loads,gzip.open('clases6.jsonl.gz')) if r['falla']]
nom=lambda Q:' '.join(''.join(str(i+1) for i in range(6) if q>>i&1) for q in Q)
def exceso(r,j):
 N=-(-j*r['p']//r['q']);e=0
 while plan(r['Q'],r['t'],r['D'],j,N+e) is None:e+=1
 return e
def menor(A,B):
 "alguna copia renombrada de A tiene cada pregunta contenida en alguna de B"
 sB=sum(1<<s for s in range(64) if any(s&b==s for b in B))
 return any(all(sB>>int(T[a])&1 for a in A) for T in TP)
G=collections.defaultdict(list)
for r in B:r['exc']=[exceso(r,j) for j in range(1,R+1)];G[r['p'],r['q']].append(r)
sal=[]
for (p,q),L in sorted(G.items()):
 mn=[a for a in L if not any(b is not a and menor(b['Q'],a['Q']) for b in L)]
 mx=[a for a in L if not any(b is not a and menor(a['Q'],b['Q']) for b in L)]
 print(f'== rho={p}/{q}: {len(L)} clases, {sum(720//r["aut"] for r in L)} etiquetadas; minimas {len(mn)}, maximas {len(mx)}')
 for k,v in collections.Counter(''.join(map(str,r['exc'])) for r in L).items():print('  exceso r=1..',R,k,'clases',v)
 for t,M in(('min',mn),('max',mx)):
  for r in M:print('  ',t,nom(r['Q']),'aut',r['aut'],''.join(map(str,r['exc'])))
 for r in L:sal.append(dict(p=p,q=q,Q=nom(r['Q']),etiquetadas=720//r['aut'],t=r['t'],D=r['D'],exceso=r['exc'],minima=r in mn,maxima=r in mx))
json.dump(sal,open('fallos6.json','w'),indent=0)
