"""Compare a locally pivotal query rule against exact dynamic programming."""
from functools import lru_cache
from fractions import Fraction
from itertools import combinations, product
from experimento_decisiones import product_weight, solve
import json


def pivotal(worlds, labels, costs=None, weights=None):
    n = len(worlds[0])
    costs = costs or (1,) * n
    weights = tuple(Fraction(v) for v in (weights or (1,) * len(worlds)))
    root = tuple(range(len(worlds)))

    @lru_cache(None)
    def rec(state):
        if len({labels[j] for j in state}) == 1:
            return Fraction(0), None
        mass = sum(weights[j] for j in state)
        chosen = None
        for bit in range(n):
            zero = tuple(j for j in state if worlds[j][bit] == 0)
            one = tuple(j for j in state if worlds[j][bit] == 1)
            if not zero or not one:
                continue
            # Pivotal if two worlds agree on every other bit but require different decisions.
            score = sum((weights[j] * weights[k] for j in zero for k in one
                         if labels[j] != labels[k] and all(worlds[j][h] == worlds[k][h] for h in range(n) if h != bit)), Fraction(0))
            candidate = (score / costs[bit], -bit, bit, zero, one)
            if chosen is None or candidate[:2] > chosen[:2]:
                chosen = candidate
        _, _, bit, zero, one = chosen
        cost = costs[bit] + sum(weights[j] for j in zero) / mass * rec(zero)[0] + sum(weights[j] for j in one) / mass * rec(one)[0]
        return cost, bit

    return rec(root)


def run():
    worlds = tuple(product((0, 1), repeat=4))
    edges = [s for k in (1, 2, 3) for s in combinations(range(4), k)]
    conditions = ((None, None), ((1, 1, 1, 2), None),
                  (None, tuple(product_weight(w, (Fraction(1, 8), Fraction(1, 8), Fraction(1, 2), Fraction(7, 8))) for w in worlds)))
    for costs, weights in conditions:
        count = pair_bad = pivotal_bad = pivotal_better = 0
        worst = None
        for k in (2, 3):
            for selected in combinations(edges, k):
                if len(set().union(*map(set, selected))) < 4:
                    continue
                labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in selected) for w in worlds)
                exact, pair = solve(worlds, labels, costs, weights)
                pivot = pivotal(worlds, labels, costs, weights)
                count += 1
                pair_bad += pair[0] > exact[0]
                pivotal_bad += pivot[0] > exact[0]
                pivotal_better += pivot[0] < pair[0]
                if worst is None or pivot[0] / exact[0] > worst[0]:
                    worst = (pivot[0] / exact[0], selected, exact[0], pivot[0])
        print(json.dumps(dict(costs=costs, weighted=weights is not None, examined=count,
                              pair_bad=pair_bad, pivotal_bad=pivotal_bad, pivotal_better=pivotal_better,
                              worst_pivotal=dict(ratio=str(worst[0]), edges=worst[1],
                                                 exact=str(worst[2]), pivotal=str(worst[3])))))


if __name__ == '__main__':
    run()
