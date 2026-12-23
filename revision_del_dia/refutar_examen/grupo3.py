import json,glob,collections as C,numpy as np
R=[x for p in glob.glob('cabeB_*.json') for x in json.load(open(p))]; print(len(R))
T=json.load(open('todo.json')); G={}
for v,k,t,n,r,m in R:
    dentro=[all(len(o)>0 for o in r[a]) for a in r]
    notab=[all(any(z not in('tabla3',) for z in o) for o in r[a]) for a in r]
    g='dentro' if all(dentro) else 'mixto' if any(dentro) else 'fuera'
    G[v,k]=(t,n,g,all(notab))
    if t=='F4' and n==1 or t=='F6' and g!='fuera': print(v,k,t,n,r,m)
print(C.Counter((t,g) for t,n,g,_ in G.values())); print('F4 por n y g',C.Counter((n,g) for t,n,g,_ in G.values() if t=='F4'))
ok=lambda f:sum(t[1] for t in f['tareas'])
def rep(nom,ks):
    ks=list(ks)
    if not ks: return
    s={e:sum(ok(T[e][str(v)][k]) for v,k in ks) for e in ('con','ric','mix','rsp','sin_inventa','ora')}
    p={e:round(100*sum(T[e][str(v)][k]['pred_ajena'][0] for v,k in ks)/sum(T[e][str(v)][k]['pred_ajena'][2] for v,k in ks),1) for e in ('con','ric','mix','rsp','sin_inventa')}
    rng=np.random.default_rng(3); vs=sorted({v for v,_ in ks}); D=np.zeros((60,2))
    out=[]
    for e in ('ric','mix','rsp','sin_inventa'):
        D[:]=0
        for v,k in ks: D[v]+=(ok(T['con'][str(v)][k])-ok(T[e][str(v)][k]),8)
        I=rng.integers(0,60,(20000,60)); s2=D[I].sum(1); m=s2[:,1]>0; q=100*s2[m,0]/s2[m,1]; out.append('%s %+.2f [%+.2f %+.2f]'%(e,100*D[:,0].sum()/D[:,1].sum(),*np.percentile(q,[2.5,97.5])))
    print(f"{nom}: {len(ks)} mundos; tareas %",{e:round(100*x/(8*len(ks)),1) for e,x in s.items()},'pred',p,'\n     ',' | '.join(out))
for t in ('F4','F6','F9'):
    for g in ('dentro','mixto','fuera'): rep(t+' '+g,[k for k,x in G.items() if x[0]==t and x[2]==g])
for n in (1,2,3): rep(f'F4 n={n}',[k for k,x in G.items() if x[0]=='F4' and x[1]==n])
rep('F4+F6 fuera',[k for k,x in G.items() if x[0] in('F4','F6') and x[2]=='fuera'])
rep('F4+F6 mixto o fuera',[k for k,x in G.items() if x[0] in('F4','F6') and x[2]!='dentro'])
rep('F4+F6+F9 fuera o mixto o tabla3',[k for k,x in G.items() if x[2]!='dentro' or x[0]=='F9'])
rep('fuera puro+F9',[k for k,x in G.items() if x[2]=='fuera' or x[0]=='F9'])
json.dump([[*k,*x] for k,x in G.items()],open('g3.json','w'))
