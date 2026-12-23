"""Rama h82: sondeo diagonal y adaptativo, y ruta por formula sin memoria. Uso: prog CARPETA_h82 mundos"""
import sys,statistics as st,random
from itertools import product
from time import perf_counter_ns as clock
sys.path.insert(0,sys.argv[1])
import experiment as E
W=int(sys.argv[2])
def diagonal(step,n,d,m):
    """Mismas premisas que discover: cada accion cambia una coordenada segun su propio valor. m*n consultas."""
    local=[{} for _ in range(d)]
    for a in range(m):
        ys=[step((v,)*d,a) for v in range(n)]
        i,=[i for i in range(d) if any(ys[v][i]!=v for v in range(n))]
        local[i][a]=tuple(y[i] for y in ys)
    return local
def adaptativo(step,n,d,m):
    """Usa ademas la familia que canonical() ya exige: por coordenada un ciclo, su inverso y un reinicio."""
    info=[[] for _ in range(d)]
    for a in range(m):
        y0,y1=step((0,)*d,a),step((1,)*d,a)
        i,=[i for i in range(d) if y0[i]!=0 or y1[i]!=1]
        info[i].append((a,y0[i],y1[i]))
    local=[]
    for i,l in enumerate(info):
        ops={};R,=[a for a,p,q in l if p==q];ops[R]=(next(p for a,p,q in l if a==R),)*n
        c=[z for z in l if z[0]!=R];F,p,q=c[0];t=[p,q]+[step((v,)*d,F)[i] for v in range(2,n-1)]
        t.append((set(range(n))-set(t)).pop());inv=[0]*n
        for x,y in enumerate(t):inv[y]=x
        ops[F]=tuple(t);ops[c[1][0]]=tuple(inv);local.append(dict(sorted(ops.items())))
    return local
def formula(step,tasks,m,n,d,disc):
    """Sin politicas guardadas: compara tres rutas cerradas (adelante, atras, reinicio+lado corto)."""
    ini=clock();cf=[E.canonical(o,n) for o in disc(step,n,d,m)];out=[]
    for j,(s,g) in enumerate(tasks):
        if j==39:cut=clock()
        x=s;L=0
        for i,(k,inv,(R,F,B)) in enumerate(cf):
            if s[i]==g[i]:continue
            u,v=inv[s[i]],inv[g[i]];a,b=(v-u)%n,(u-v)%n
            r=1+min(v,n-v)
            if r<min(a,b):
                x=step(x,R);h=v if v<=n-v else -(n-v);L+=1
            else:h=a if a<=b else -b
            for _ in range(abs(h)):x=step(x,F if h>0 else B)
            L+=abs(h)
        assert x==g;out.append(L)
    fin=clock();return out,((fin-ini)/1000,(fin-cut)/1000)
r=random.Random(5)
for n,d in [(7,3),(5,4)]:
    q={'publicado':[], 'diagonal':[], 'adaptativo':[]};tm={}
    for s in range(3400000,3400000+W):
        step,tasks,m=E.environment(s,n,d);ref=None
        for nom,f in (('publicado',E.discover),('diagonal',diagonal),('adaptativo',adaptativo)):
            c=[0]
            def cont(x,a):c[0]+=1;return step(x,a)
            loc=f(cont,n,d,m);q[nom].append(c[0])
            if ref is None:ref=loc
            assert loc==ref
        for x in product(range(n),repeat=d):      # auditoria de todas las aristas
            for i,o in enumerate(ref):
                for a,t in o.items():assert step(x,a)==x[:i]+(t[x[i]],)+x[i+1:]
        lon=E.audit(step,n,d,m,tasks) if s<3400000+20 else E.solve(step,tasks,m,n,d,'full')[0]
        if s<3400000+40:
            mods={'publicado_compartida':lambda:E.solve(step,tasks,m,n,d,'shared'),'publicado_completa':lambda:E.solve(step,tasks,m,n,d,'full'),
              'formula':lambda:formula(step,tasks,m,n,d,E.discover),'formula+diagonal':lambda:formula(step,tasks,m,n,d,diagonal)}
            z={k:[] for k in mods}
            for rep in range(10):
                l=list(mods);r.shuffle(l)
                for k in l:
                    o,t=mods[k]();assert o==lon
                    if rep:z[k].append(t[:2])
            for k,v in z.items():tm.setdefault(k,[]).append([st.median(t[j] for t in v) for j in (0,1)])
    print(n,d,{k:(st.mean(v),min(v),max(v)) for k,v in q.items()},'mundos',W,'aristas',n**d*m)
    for k,v in tm.items():print('  us total/final',k,round(st.mean(t[0] for t in v),1),round(st.mean(t[1] for t in v),1))
