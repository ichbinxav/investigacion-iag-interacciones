"""F. Marcas distintas frente al plan de bits de H110 en la capa periodica de protected.py."""
import sys,random,json
def main():
    tot={'bits':[], 'marcas':[]}
    sys.path.insert(0,sys.argv[1])
    from robust import recover,schedule
    fis={'bits':0,'marcas':0,'historial':0};ok={'bits':0,'marcas':0};N=0
    for seed in range(910030000,910030300):
        r=random.Random(seed);n=r.randrange(2,7);pairs=[tuple(sorted(r.sample(range(n),2))) for _ in range(n)]
        base=len(schedule(pairs));fis['historial']+=39*n
        for t in range(11):
            N+=1;true=[r.choice(p) for p in pairs]
            # fallo en cualquiera de las rondas posibles, o ninguno (1 de cada 5)
            wrong=r.randrange(base+1) if r.random()<.8 else -1;cnt=[]
            def ask(S):
                y=[int(v in S) for v in true]
                if len(cnt)==wrong:
                    b=r.randrange(1,2**n);y=[v^((b>>j)&1) for j,v in enumerate(y)]
                cnt.append(1);return y
            y,q=recover(pairs,ask);ok['bits']+=y==true;tot['bits'].append(q);fis['bits']+=n*q
            wrong=r.randrange(3) if r.random()<.8 else -1;c2=[]
            def marks():
                y=list(true)
                if len(c2)==wrong:
                    while y==true:   # corrupcion adversaria: valores legales del par cuando existe
                        y=[r.choice(p) for p in pairs]
                c2.append(1);return y
            a,b=marks(),marks()
            if a!=b:
                z=marks();a=[z[i] if a[i]!=b[i] else a[i] for i in range(n)]
            ok['marcas']+=a==true;tot['marcas'].append(len(c2));fis['marcas']+=n*len(c2)
    out=dict(casos=N,ok=ok,rondas={k:sum(v)/N for k,v in tot.items()},max={k:max(v) for k,v in tot.items()},ejecuciones=fis)
    print(out);json.dump(out,open(sys.argv[2],'w'),indent=1)
main()
