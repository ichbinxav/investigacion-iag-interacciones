"""IC de H100 agrupando por regla. CSV por la entrada estandar. Uso: unzip -p ZIP episodes.csv | h100_grupos.py nombre"""
import sys,csv,collections,statistics as st,random
d=collections.defaultdict(list)
rd=csv.DictReader(sys.stdin)
for z in rd:d[int(z['metric']),int(z['mode']),int(z['rule']),int(z['world'])].append(float(z['ns']))
print(sys.argv[1],len(d),'grupos;',{len(v) for v in d.values()},'repeticiones')
for me in sorted({k[0] for k in d}):
    T={}
    for (a,m,r,w),v in d.items():
        if a==me:T.setdefault((r,w),{})[m]=st.median(v)
    rules=collections.defaultdict(list)
    for (r,w),v in T.items():rules[r].append(v)
    mean=[round(st.mean(v[m] for v in T.values()),3) for m in range(4)];out=[]
    for m in(1,2,3):
        rr=random.Random(12);K=list(rules)
        f=lambda ks:100*(1-sum(v[0] for k in ks for v in rules[k])/sum(v[m] for k in ks for v in rules[k]))
        b=sorted(f(rr.choices(K,k=len(K))) for _ in range(3000));out.append((round(f(K),2),round(b[75],2),round(b[-76],2),'reglas ganadas %d/%d'%(sum(sum(v[0] for v in rules[k])<sum(v[m] for v in rules[k]) for k in K),len(K))))
    print(' metrica',me,mean,out)
