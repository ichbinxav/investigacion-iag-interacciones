"""cancel.decoder contra un mentiroso exhaustivo propio (recorre todas las decisiones por reejecucion)."""
import sys,json
sys.path.insert(0,sys.argv[2])
from cancel import decoder
R={}
for f in (0,1,2,3):
    for L in (1,2,3):
        if f==3 and L==3: continue
        pend=[()]; n=0; peor=0; mal=0; limpio=None
        while pend:
            plan=pend.pop(); log=[]
            def lee(w):
                i=len(log); usadas=sum(1 for z in log if z)
                d=plan[i] if i<len(plan) else 0
                log.append(d); opc.append(usadas)
                return ((0,1),(1,0),(0,1,1))[d] if w!=(9,) else ((0,),(0,0),())[d]
            opc=[]; ask=decoder(lee,f); r=[ask(w)==((0,) if w==(9,) else (0,1)) for w in [(9,),(1,1),(2,2)][:L]]
            n+=1; mal+=not all(r); peor=max(peor,ask.stats['calls']); 
            if not plan: limpio=ask.stats['calls']
            for i in range(len(plan),len(log)):
                if opc[i]<f:
                    for d in (1,2): pend.append(plan+(0,)*(i-len(plan))+(d,))
        R[f'f{f}L{L}']=dict(historias=n,errores=mal,peor=peor,cota=(f+1)*L+f,sin_mentiras=limpio,plan_fijo=(2*f+1)*L)
print(json.dumps(R,indent=0)); json.dump(R,open(sys.argv[1]+'/p5.json','w'))
