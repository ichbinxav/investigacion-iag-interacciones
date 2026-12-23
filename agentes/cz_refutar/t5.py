"""5: H99. Reutilizar con producto acumulado (codigo del otro agente) frente a dos frios propios.
Uso: t5.py RUTA_H91 e2_lstar.py mundos salida"""
import sys,json,random
from collections import deque
src=open(sys.argv[2]).read();assert src.rstrip().endswith('main()')
ns={'__name__':'x'};av=sys.argv[:];sys.argv=[av[0],av[1]];exec(src.rstrip()[:-len('main()')],ns);sys.argv=av
DFA,Tester,compare,tree,lstar,reuse,product,minimal,graph=[ns[k] for k in ('DFA','Tester','compare','tree','lstar','reuse','product','minimal','graph')]
def rpni(A,t):
    """frio: 0 pertenencias salvo la palabra vacia. Fusiona estados de un arbol de prefijos con los contraejemplos (etiqueta conocida gratis)."""
    lab={():t.member(())}
    while True:
        P=sorted({w[:i] for w in lab for i in range(len(w)+1)},key=lambda w:(len(w),w));ix={w:i for i,w in enumerate(P)}
        ch=[[ix.get(w+(a,)) for a in range(A)] for w in P];l=[lab.get(w) for w in P]
        # fusion con union-find y plegado determinista
        def funde(state,a,b):
            par,ch,l=[x[:] for x in state[0:1]][0],[r[:] for r in state[1]],state[2][:]
            def f(x):
                while par[x]!=x:x=par[x]
                return x
            q=[(a,b)]
            while q:
                a,b=q.pop();a,b=f(a),f(b)
                if a==b:continue
                if a>b:a,b=b,a
                if l[a] is not None and l[b] is not None and l[a]!=l[b]:return None
                par[b]=a
                if l[a] is None:l[a]=l[b]
                for x in range(A):
                    u,v=ch[a][x],ch[b][x]
                    if u is None:ch[a][x]=v
                    elif v is not None:q.append((u,v))
            return par,ch,l
        st=(list(range(len(P))),ch,l)
        def f(x):
            while st[0][x]!=x:x=st[0][x]
            return x
        rojo=[0]
        while True:
            azul=sorted({f(c) for r in rojo for c in st[1][r] if c is not None}-set(rojo))
            if not azul:break
            b=azul[0]
            for r in rojo:
                z=funde(st,r,b)
                if z:st=z;rojo=sorted({f(r) for r in rojo});break
            else:rojo.append(b)
        num={r:i for i,r in enumerate(rojo)}
        h=DFA([[num[f(c)] if c is not None else i for c in st[1][r]] for i,r in enumerate(rojo)],[bool(st[2][r]) for r in rojo])
        for w,v in lab.items():assert h.run(w)==v
        w=t.equivalent(h)
        if w is None:return h
        lab[w]=not h.run(w);t.cache.setdefault(w,lab[w]);t.gratis=getattr(t,'gratis',0)+1
def perezoso(A,t):
    """arbol que no pregunta por una transicion hasta que un contraejemplo pasa por ella; mientras, supone que vuelve al inicio."""
    acc=[()];root=['in',(),{True:None,False:None}];root[2][t.member(())]=['leaf',0];tr={}
    def sift(w):
        nd=root
        while nd[0]=='in':
            b=t.member(w+nd[1]);nx=nd[2][b]
            if nx is None:acc.append(w);nx=['leaf',len(acc)-1];nd[2][b]=nx
            nd=nx
        return nd[1]
    while True:
        h=DFA([[tr.get((i,a),0) for a in range(A)] for i in range(len(acc))],[t.member(p) for p in acc]);w=t.equivalent(h)
        if w is None:return h
        real=not h.run(w)
        if w not in t.cache:t.cache[w]=real;t.gratis=getattr(t,'gratis',0)+1
        while True:
            # primera transicion no comprobada del recorrido
            s=0;cambia=False;st=[0]
            for a in w:
                if (s,a) not in tr:tr[s,a]=sift(acc[s]+(a,));cambia=True
                s=tr[s,a];st.append(s)
            if (t.member(acc[s]))!=real:
                val=lambda i:t.member(acc[st[i]]+w[i:])
                lo,hi=0,len(w);v0=real
                while hi-lo>1:
                    m=(lo+hi)//2
                    if val(m)==v0:lo=m
                    else:hi=m
                old=st[hi];suf=w[hi:];new=acc[st[lo]]+(w[lo],);acc.append(new);k=len(acc)-1
                def rep(nd):
                    for b in (True,False):
                        c=nd[2][b]
                        if c is None:continue
                        if c[0]=='leaf':
                            if c[1]==old:
                                bn=t.member(new+suf);assert bn!=t.member(acc[old]+suf);nd[2][b]=['in',suf,{bn:['leaf',k],(not bn):['leaf',old]}];return True
                        elif rep(c):return True
                    return False
                assert rep(root)
                for key in [q for q,v in tr.items() if v==old]:del tr[key]
            else:break
W=int(sys.argv[3]);out=[]
for kind,off in (('random',0),('modular',1000),('pattern',2000)):
    for i in range(W):
        r=random.Random(8810000+off+i);A=2+i%2;n=r.randrange(4,11);f=graph(r,kind,n,A);T=[DFA(f,[r.randrange(2) for _ in range(n)])]
        T+= [DFA(f if j<4 else graph(r,'random',n,A),[r.randrange(2) for _ in range(n)]) for j in range(6)]
        rec=dict(kind=kind,w=i,m={})
        for modo in ('frio_arbol','frio_perezoso','frio_rpni','acum'):
            res=[];acum=None
            for j,g in enumerate(T):
                t=Tester(g,('X',0),random.Random(1));t.gratis=0
                if modo=='frio_arbol' or (modo=='acum' and j==0):m=tree(A,t)
                elif modo=='frio_perezoso':m=perezoso(A,t)
                elif modo=='frio_rpni':m=rpni(A,t)
                else:m,_=reuse(acum,t,A,'T')
                if modo=='acum':
                    if j==0:acum=m
                    else:
                        J=product(acum,minimal(m))
                        if len(J.f)<=len(acum.f)+len(m.f)-1:acum=J
                assert compare(g,m)[0] is None
                if modo in ('frio_arbol','acum'):t.gratis=t.eq-1  # misma regla: la etiqueta del contraejemplo es gratis para todos
                res.append([len(t.cache)-t.gratis,t.eq])
            rec['m'][modo]=res
        out.append(rec)
json.dump(out,open(sys.argv[4],'w'));g=random.Random(5)
for L in (0,1,2,5,20):
    tot=lambda rec,m:sum(a+L*b for a,b in rec['m'][m]);S='L=%d '%L
    base=[tot(r,'acum') for r in out];S+='acum %.1f'%(sum(base)/len(out))
    for m in ('frio_arbol','frio_perezoso','frio_rpni'):
        v=[(tot(r,'acum'),tot(r,m)) for r in out];fr=lambda z:100*(1-sum(a for a,_ in z)/sum(b for _,b in z));q=sorted(fr(g.choices(v,k=len(v))) for _ in range(1000))
        S+=' | %s %.1f ahorro de acum %.1f [%.1f; %.1f]'%(m,sum(b for _,b in v)/len(v),fr(v),q[25],q[974])
    print(S)
for m in ('frio_arbol','frio_perezoso','frio_rpni','acum'):print(m,'equivalencias por mundo %.1f'%(sum(b for r in out for _,b in r['m'][m])/len(out)),'pertenencias mismo grafo %.1f'%(sum(r['m'][m][j][0] for r in out for j in range(1,5))/4/len(out)),'eq mismo grafo %.2f'%(sum(r['m'][m][j][1] for r in out for j in range(1,5))/4/len(out)),'otro grafo %.1f'%(sum(r['m'][m][j][0] for r in out for j in (5,6))/2/len(out)))
