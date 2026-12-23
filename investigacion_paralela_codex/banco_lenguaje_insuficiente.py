"""Tiny exact benchmark: catalogue fit, passive ambiguity and interventions.

No training, noise or hidden data. Each candidate is a truth table on (x,a).
"""
from itertools import product
import json

QUERIES = tuple(product((0, 1), repeat=2))
CATALOGUE = {
    'x': lambda x, a: x,
    'not_x': lambda x, a: 1 - x,
    'a': lambda x, a: a,
    'not_a': lambda x, a: 1 - a,
}
TRUTHS = dict(CATALOGUE, xor=lambda x, a: x ^ a, and_=lambda x, a: x & a)


def episode(truth, actions):
    # First maximize disagreement among surviving catalogue members. After
    # only one survives, select an unused query that contrasts passive and active.
    survivors = set(CATALOGUE)
    used = set()
    log = []
    for _ in range(len(QUERIES)):
        available = [q for q in actions if q not in used]
        if not available or not survivors:
            break
        def score(q):
            outcomes = [CATALOGUE[h](*q) for h in survivors]
            return (len(set(outcomes)), -abs(sum(outcomes) * 2 - len(outcomes)), q[1], -q[0])
        q = max(available, key=score)
        used.add(q)
        y = truth(*q)
        survivors = {h for h in survivors if CATALOGUE[h](*q) == y}
        log.append(dict(query=q, result=y, survivors=sorted(survivors)))
    return dict(status='outside' if not survivors else 'compatible', queries=len(log), log=log)


def main():
    for mode, actions in [('passive', tuple(q for q in QUERIES if q[1] == 0)),
                          ('intervention', QUERIES)]:
        for name, truth in TRUTHS.items():
            result = episode(truth, actions)
            print(json.dumps(dict(mode=mode, truth=name, status=result['status'],
                                  queries=result['queries'], log=result['log'])))


if __name__ == '__main__':
    main()
