"""Rival sin certificado: misma induccion, comprobando con palabras al azar."""
import sys,json
sys.path.insert(0,sys.argv[2]); sys.path.insert(0,sys.argv[1])
from propio import *; from random import Random; from copy import deepcopy
from isolated import bootstrap; from run import benchmark; from worlds import source
from compact import PrefixSession,refine,output; from inquire import access; from engine import Stop
g,_=bootstrap(); B=[10,20,50,100,200]; res={}
for seed in map(int,sys.argv[3].split(',')):
    for fam,L in benchmark(seed).items():
        for i,p in enumerate(L):
            n,q=source(p); s=PrefixSession(n,q,10**6); act=deepcopy(g); R=Random(seed*7+i); mod=None; hitos={}
            def anota(lim):
                for b in B:
                    if b not in hitos and lim>=b: hitos[b]=mod is not None and equivalentes(mod,p) is True
            def nuevo():
                while True:
                    antes=mod_; r=s.synth(act); reps,_=access(r)
                    f=next((w for w,y in s.direct.items() if output(r,w)!=y),None)
                    if f is None: return r
                    x=list(refine(s,r,reps,f))
                    if x in act['probes']: return r
                    act['probes'].append(x)
            mod_=None
            try:
                x=nuevo(); anota(len(s.direct)-1); mod=x
                while len(hitos)<len(B):
                    w=tuple(R.choices(range(n),k=R.randint(2,8)))
                    if w in s.cache or w in s.cover: continue
                    y=s.ask(w); anota(len(s.direct)-1)
                    if y!=output(mod,w): mod=nuevo(); 
            except Stop: pass
            for b in B: res.setdefault(fam,{}).setdefault(b,[0,0]); res[fam][b][0]+=bool(hitos.get(b)); res[fam][b][1]+=1
tot={b:[sum(res[f][b][j] for f in res) for j in (0,1)] for b in B}
print(json.dumps(dict(por_familia=res,total=tot))); json.dump(dict(por_familia=res,total=tot),open(sys.argv[1]+'/p3.json','w'))
