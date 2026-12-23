"""3: enumeracion de todas las funciones alcanzables componiendo las 13 operaciones; busca biyectiva no afin."""
import itertools,sys,time
q=2
fs=[('rev',lambda s:s[::-1]),('flip',lambda s:tuple(1-x for x in s)),('rot',lambda s:s[-1:]+s[:-1]),('shift',lambda s:(0,)+s[:-1] if s else s),
('gray',lambda s:s[:1]+tuple(x^y for x,y in zip(s,s[1:]))),('prefixxor',lambda s:tuple(sum(s[:i+1])%2 for i in range(len(s)))),
('paritymask',lambda s:tuple(x if i%2 else 0 for i,x in enumerate(s))),('dropzeros',lambda s:tuple(x for x in s if x)),('tail',lambda s:s[1:]),('init',lambda s:s[:-1]),
('swap',lambda s:tuple(s[i^1] if i^1<len(s) else x for i,x in enumerate(s))),('orprev',lambda s:s[:1]+tuple(x|y for x,y in zip(s,s[1:]))),('andprev',lambda s:s[:1]+tuple(x&y for x,y in zip(s,s[1:])))]
for n in (3,4):
    P=[w for k in range(n+1) for w in itertools.product((0,1),repeat=k)];ix={w:i for i,w in enumerate(P)}
    T=[bytes([ix[f(w)] for w in P])+bytes(range(len(P),256)) for _,f in fs]
    assert all(len(f(w))<=len(w) for _,f in fs for w in P)
    ini=bytes(ix[w] for w in P if len(w)==n);vis={ini};cap=[ini];prof=0;bi=naf=0;t=time.time();lim=int(sys.argv[1])
    def mira(s):
        if len(set(s))<2**n or any(len(P[i])<n for i in s):return 0,0
        v=[int(''.join(map(str,P[i])),2) for i in s];return 1,any(v[a]^v[b]^v[a^b]^v[0] for a in range(2**n) for b in range(a))
    b,_=mira(ini);bi+=b
    while cap and len(vis)<lim:
        prof+=1;nx=[]
        for s in cap:
            for t_ in T:
                u=s.translate(t_)
                if u not in vis:
                    vis.add(u);nx.append(u);b,na=mira(u);bi+=b;naf+=na
        cap=nx
    print('n',n,'funciones',len(vis),'profundidad',prof,'cierre completo',not cap,'biyectivas',bi,'no afines',naf,round(time.time()-t,1),'s',flush=True)
