"""A. Rival de palabra larga al azar frente a H106-H107. Uso: python a_*.py CARPETA_H101"""
import sys,os,json,random
os.chdir(sys.argv[1]);sys.path.insert(0,'.')
from reuse import *
def longsel(pool,oracle,n,r):
    used=[]
    while len(pool)>1:
        if all(proof(pool[0],b)[0] is None for b in pool[1:]):break
        x=''.join(r.choices('01',k=n));y=oracle(x);used.append(x)
        pool=[b for b in pool if run(b,x)==y];assert pool
        if len(used)>50:return pool[0],used
    return pool[0],used
def lazy(pool,oracle,L=40,seed=5):
    # palabras fijas, las mismas para todas las tareas, y parada igual
    return longsel(pool,oracle,L,random.Random(seed))
def main():
    ops=atomic();rows=[]
    lib=[(k,v['model']) for k,v in json.load(open('library.json')).items()]
    fresh=[]
    for i in range(100):
        r=random.Random(910000000+i);fresh.append(('n%d'%i,make(r,r.randrange(2,10))))
    for grupo,src in (('biblioteca',lib),('nuevas',fresh)):
        for idx,(name,m) in enumerate(src):
            r=random.Random(910010000+idx+(5000 if grupo=='nuevas' else 0))
            pool=[pipe(pipe(p,m),q) for p,q in product(ops,repeat=2)]
            ch=list(product(range(6),repeat=2));r.shuffle(ch);tg=[]
            for i,j in ch:
                t=pipe(pipe(ops[i],m),ops[j])
                if any(proof(t,b)[0] is None for b in tg+[m]):continue
                tg.append(t);ask=lambda x:run(ops[j],run(m,run(ops[i],x)))
                rec=dict(grupo=grupo,m=name)
                for nom,f in (('activo',lambda:select(pool,ask,True)),('corto',lambda:select(pool,ask,False)),
                              ('az20',lambda:longsel(pool,ask,20,r)),('az40',lambda:longsel(pool,ask,40,r)),('az80',lambda:longsel(pool,ask,80,r)),('fija40',lambda:lazy(pool,ask))):
                    a,u=f();rec[nom]=(len(u),sum(map(len,u)),proof(a,t)[0] is None)
                rows.append(rec)
                if len(tg)==3:break
    out={}
    for g in ('biblioteca','nuevas'):
        R=[x for x in rows if x['grupo']==g];out[g]=dict(tareas=len(R))
        for k in ('activo','corto','az20','az40','az80','fija40'):
            by={}
            for x in R:by.setdefault(x['m'],[]).append(x[k][0])
            v=list(by.values());b=random.Random(1);ms=[]
            for _ in range(1000):
                s=[z for w in b.choices(v,k=len(v)) for z in w];ms.append(sum(s)/len(s))
            ms.sort()
            out[g][k]=dict(preguntas=sum(x[k][0] for x in R),media=round(sum(x[k][0] for x in R)/len(R),3),ic95=[round(ms[25],3),round(ms[974],3)],bits=sum(x[k][1] for x in R),exactas=sum(x[k][2] for x in R))
    json.dump(out,open(sys.argv[2],'w'),indent=1);print(json.dumps(out,indent=0))
main()
