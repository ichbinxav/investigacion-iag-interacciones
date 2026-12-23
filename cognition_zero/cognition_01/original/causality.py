#!/usr/bin/env python3
"""Symmetric two-variable causal toy model.
Observations cannot distinguish X->Y from Y->X under the stated prior.
Intervene on X, estimate change in Y, estimate noise from observed data.
"""
import json, random, argparse
from pathlib import Path
def run():
    rows=[]
    for p in (0.1,0.25,0.4):
        for budget in (32,128):
            counts={'passive_correct':0,'active_correct':0}
            for w in range(500):
                rng=random.Random(900000+w+int(p*100)*1000+budget*100000)
                xy=bool(w%2)
                def observe():
                    v=rng.randrange(2); n=int(rng.random()<p)
                    return (v,v^n) if xy else (v^n,v)
                def intervene(x):
                    # surgical manipulation of X: if X causes Y, Y changes.
                    return (x^int(rng.random()<p)) if xy else rng.randrange(2)
                obs=[observe() for _ in range(budget//2)]
                passive_extra=[observe() for _ in range(budget//2)]
                # Marginal observed joint distribution is mathematically identical
                # in both directions. Equal prior => random tie breaking is optimal.
                guess=bool(rng.randrange(2))
                counts['passive_correct']+=int(guess==xy)
                est_p=sum(x!=y for x,y in obs)/len(obs)
                n=budget//4
                delta=(sum(intervene(1) for _ in range(n))-sum(intervene(0) for _ in range(n)))/n
                threshold=max(0,(1-2*est_p)/2)
                active_guess=delta>threshold or (delta==threshold and bool(rng.randrange(2)))
                counts['active_correct']+=int(active_guess==xy)
            rows.append(dict(noise=p,budget=budget,worlds=500,**counts))
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('causality_results.json'));a=p.parse_args()
    rows=run();a.out.write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
