"""Decisiones simultáneas. Python 3.12, numpy, matplotlib, scikit-learn."""
import csv
from pathlib import Path
from itertools import permutations
from functools import cache
import numpy as np

def fuentes():
    for name in 'abalone air bike concrete power temperaturas wine'.split():
        root = Path(__file__).resolve().parents[2]
        path = root/'interacciones_recuperadas'/'XXXV'/'datos'/(name+'.csv')
        if not path.exists():
            path = Path(__file__).with_name('datos_'+name+'.csv')
        with path.open() as f:
            a = np.array([float(r[-1]) for r in list(csv.reader(f))[1:] if r])
        t = len(a)//3
        b = a[t:] > sorted(a[:t])[int(t*.95)]
        yield name,b[:len(b)//6*6].reshape(-1,6)
    from sklearn.datasets import load_digits
    import matplotlib
    yield 'digits',load_digits().images[:,3,1:7] >= 8
    with np.load(Path(matplotlib.get_data_path())/'sample_data/jacksboro_fault_dem.npz') as data:
        z = abs(np.diff(data['elevation'].astype(float),axis=1))>5
        yield 'relieve',z[:,:z.shape[1]//6*6].reshape(-1,6)

def compila(y,obs,cost):
    # Cada estado es un conjunto de mundos. Ninguna probabilidad descarta mundos.
    full = tuple(range(len(y)))
    graph = {}
    def expand(s):
        if s in graph: return
        graph[s] = {}
        if len({y[i] for i in s}) == 1: return
        for j,o in enumerate(obs):
            parts = {}
            for i in s: parts.setdefault(o[i],[]).append(i)
            if len(parts)<2: continue
            children = {v:tuple(u) for v,u in parts.items()}
            graph[s][j] = children
            for u in children.values(): expand(u)
        if not graph[s]: raise ValueError('Salida no identificable')
    expand(full)
    states = sorted(graph,key=len)
    def plan(weights):
        values,policy = {},{}
        for s in states:
            if not graph[s]:
                values[s] = 0
                continue
            mass = sum(weights[i] for i in s)
            values[s],policy[s] = min((mass*cost[j]+sum(values[t] for t in ch.values()),j)
                                      for j,ch in graph[s].items())
        return policy,values[full]
    def run(policy,read):
        s,total = full,0
        while graph[s]:
            j = policy[s]
            total += cost[j]
            s = graph[s][j][read(j)]
        return y[s[0]],total,s
    return plan,run

def prueba():
    X = [[(i>>j)&1 for j in range(6)] for i in range(64)]
    O = list(zip(*X))
    orders = list(permutations(range(6)))
    print('tarea,fuente,bloques,auditorias,parcial,motor,sin_aprender,independiente,fijo_aprendido,izquierda,derecha,mejor_fijo_posterior,errores')
    for tag,fn in [('alarma',lambda x:any(x)),('ventanas',lambda x:tuple(sum(x[i:i+4])>=2 for i in range(3))),
                   ('calculo',lambda x:(x[1+x[0]],x[3+x[0]],x[5]))]:
        y = list(map(fn,X))
        plan,run = compila(y,O,[1]*6)
        @cache
        def costes(weights):
            policy,v = plan(weights)
            result = []
            for x,truth in zip(X,y):
                out,c,leaf = run(policy,x.__getitem__)
                if out!=truth: raise RuntimeError('certificado incorrecto')
                result.append(c)
            assert sum(a*b for a,b in zip(weights,result))==v
            return result,policy
        prior = costes((1,)*64)[0]
        # Para cada orden se omiten las variables que ya no pueden afectar a Y.
        @cache
        def relevant(s,j):
            return any(y[i]!=y[i^(1<<j)] for i in s)
        @cache
        def fixed(s,order):
            if not order: return {i:0 for i in s}
            j = order[0]
            if not relevant(s,j): return fixed(s,order[1:])
            return {i:c+1 for b in (0,1) for i,c in fixed(tuple(i for i in s if X[i][j]==b),order[1:]).items()}
        F = np.array([[d[i] for i in range(64)] for d in (fixed(tuple(range(64)),o) for o in orders)])
        for name,rows in fuentes():
            ids = rows.astype(int) @ (1<<np.arange(6))
            counts = [0]*64
            sums = np.zeros(4,dtype=int)
            audits = partial = 0
            freq = np.ones(64)
            pending = np.zeros(64)
            for t,i in enumerate(ids):
                if t%32==0:
                    freq += pending
                    pending.fill(0)
                    pc,active = costes(tuple(round(float(v)*1000000) for v in freq))
                    joint = costes(tuple(1+64*c for c in counts))[0]
                    ones = [sum(counts[k] for k in range(64) if X[k][j]) for j in range(6)]
                    import math
                    ind = costes(tuple(math.prod(1+2*(v if bit else audits-v) for bit,v in zip(x,ones)) for x in X))[0]
                    chosen = (F @ counts).argmin()
                if t%32==0:
                    counts[i]+=1
                    audits+=1
                    sums[[0,2,3]]+=6
                else:
                    sums[[0,2,3]]+=[joint[i],ind[i],F[chosen,i]]
                # La política recibe solo la lectura solicitada.
                answer,paid,observed = run(active,rows[t].__getitem__)
                if answer != y[i] or paid != pc[i]:
                    raise RuntimeError('Fallo en la ejecución')
                partial += paid
                ids_leaf = list(observed)
                weights = freq[ids_leaf]
                pending[ids_leaf] += weights/weights.sum()
                sums[1]+=prior[i]
            totals = F @ np.bincount(ids,minlength=64)
            print(tag,name,len(ids),audits,partial,*sums,totals[0],totals[-1],min(totals),0,sep=',')
        costes.cache_clear()
        fixed.cache_clear()
        relevant.cache_clear()

if __name__=='__main__': prueba()
