"""Finite exact decision certification versus shared pair separation.

Each world is a bit vector; decision signatures can be arbitrary binary vectors.
All worlds have equal prior probability. Observation i reveals bit i at unit cost.
"""
from functools import lru_cache
from fractions import Fraction
from itertools import product, combinations
import json


def solve(worlds, labels, costs=None, weights=None):
    n = len(worlds[0])
    costs = costs or (1,) * n
    weights = tuple(Fraction(v) for v in (weights or (1,) * len(worlds)))
    root = tuple(range(len(worlds)))

    @lru_cache(None)
    def mass(state):
        return sum((weights[j] for j in state), Fraction(0))

    def split(state, bit):
        return tuple(j for j in state if worlds[j][bit] == 0), tuple(j for j in state if worlds[j][bit] == 1)

    @lru_cache(None)
    def optimum(state):
        if len({labels[j] for j in state}) == 1:
            return Fraction(0), None
        choices = []
        for bit in range(n):
            left, right = split(state, bit)
            if not left or not right:
                continue
            cost = costs[bit] + mass(left) / mass(state) * optimum(left)[0] + mass(right) / mass(state) * optimum(right)[0]
            choices.append((cost, bit))
        return min(choices)

    @lru_cache(None)
    def greedy(state):
        if len({labels[j] for j in state}) == 1:
            return Fraction(0), None
        choices = []
        for bit in range(n):
            left, right = split(state, bit)
            if not left or not right:
                continue
            separated = sum((weights[j] * weights[k] for offset, j in enumerate(state)
                            for k in state[offset + 1:] if labels[j] != labels[k] and worlds[j][bit] != worlds[k][bit]), Fraction(0))
            choices.append((-Fraction(separated, costs[bit]), bit, left, right))
        _, bit, left, right = min(choices)
        cost = costs[bit] + mass(left) / mass(state) * greedy(left)[0] + mass(right) / mass(state) * greedy(right)[0]
        return cost, bit

    return optimum(root), greedy(root)


def main():
    # All mappings on all 3-bit worlds, quotienting complementary decisions.
    worlds = list(product((0, 1), repeat=3))
    bad = []
    for mask in range(1, 1 << (len(worlds) - 1)):
        labels = tuple((mask >> j) & 1 for j in range(len(worlds)))
        exact, proposed = solve(worlds, labels)
        if proposed[0] > exact[0]:
            bad.append(dict(mask=mask, exact=str(exact[0]), greedy=str(proposed[0]),
                            exact_first=exact[1], greedy_first=proposed[1]))
    print(json.dumps(dict(worlds=len(worlds), problems=127, counterexamples=len(bad),
                          first=bad[0] if bad else None,
                          worst=max(bad, key=lambda x: Fraction(x['greedy']) / Fraction(x['exact'])) if bad else None), indent=2))
    # Three overlapping monotone OR decisions, closer to Interacciones.
    for edges in (((0, 1), (1, 2)), ((0, 1), (1, 2), (0, 2))):
        decisions = tuple(tuple(int(any(w[i] for i in edge)) for edge in edges) for w in worlds)
        exact, proposed = solve(worlds, decisions)
        print(json.dumps(dict(edges=edges, exact=str(exact[0]), greedy=str(proposed[0]),
                              exact_first=exact[1], greedy_first=proposed[1])))
    n = 4
    worlds = list(product((0, 1), repeat=n))
    subsets = [s for k in (1, 2, 3) for s in combinations(range(n), k)]
    losses = []
    checked = 0
    for k in (2, 3):
        for edges in combinations(subsets, k):
            if len(set().union(*map(set, edges))) < n:
                continue
            labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in edges) for w in worlds)
            exact, proposed = solve(worlds, labels)
            checked += 1
            if proposed[0] > exact[0]:
                losses.append((edges, exact, proposed))
    worst_or = max(losses, key=lambda x: x[2][0] / x[1][0]) if losses else None
    worst_details = (dict(edges=worst_or[0], exact=str(worst_or[1][0]),
                          greedy=str(worst_or[2][0]), ratio=str(worst_or[2][0] / worst_or[1][0]))
                     if worst_or else None)
    print(json.dumps(dict(family='OR shared, 4 bits, 2 or 3 tasks', checked=checked,
                          losses=len(losses), worst=worst_details)))
    n = 5
    worlds = list(product((0, 1), repeat=n))
    edges = list(combinations(range(n), 2))
    checked = 0
    losses = []
    for k in (2, 3, 4):
        for selected in combinations(edges, k):
            if len(set().union(*map(set, selected))) < n:
                continue
            labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in selected) for w in worlds)
            exact, proposed = solve(worlds, labels)
            checked += 1
            if proposed[0] > exact[0]:
                losses.append((selected, exact, proposed))
    worst_or = max(losses, key=lambda x: x[2][0] / x[1][0]) if losses else None
    print(json.dumps(dict(family='OR shared, 5 bits, 2-4 pair tasks', checked=checked,
                          losses=len(losses), worst=(dict(edges=worst_or[0], exact=str(worst_or[1][0]),
                              greedy=str(worst_or[2][0])) if worst_or else None))))
    n = 4
    worlds = list(product((0, 1), repeat=n))
    subsets = [s for k in (1, 2, 3) for s in combinations(range(n), k)]
    checked = 0
    losses = []
    for costs in ((1, 1, 1, 2), (1, 1, 2, 3), (1, 2, 3, 5), (1, 1, 3, 7)):
        for k in (2, 3):
            for selected in combinations(subsets, k):
                if len(set().union(*map(set, selected))) < n:
                    continue
                labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in selected) for w in worlds)
                exact, proposed = solve(worlds, labels, costs)
                checked += 1
                if proposed[0] > exact[0]:
                    losses.append((costs, selected, exact, proposed))
    worst = max(losses, key=lambda x: x[3][0] / x[2][0]) if losses else None
    print(json.dumps(dict(family='OR shared, 4 bits, heterogeneous costs', checked=checked,
                          losses=len(losses), worst=(dict(costs=worst[0], edges=worst[1],
                              exact=str(worst[2][0]), greedy=str(worst[3][0])) if worst else None))))
    # Product priors. Four predetermined asymmetric priors, all with unit observation costs.
    prior_vectors = ((Fraction(1, 4),) * 4,
                     (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1, 2)),
                     (Fraction(1, 8), Fraction(3, 8), Fraction(5, 8), Fraction(7, 8)),
                     (Fraction(1, 8), Fraction(1, 8), Fraction(1, 2), Fraction(7, 8)))
    losses = []
    checked = 0
    for probabilities in prior_vectors:
        weights = tuple(product_weight(w, probabilities) for w in worlds)
        for k in (2, 3):
            for selected in combinations(subsets, k):
                if len(set().union(*map(set, selected))) < n:
                    continue
                labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in selected) for w in worlds)
                exact, proposed = solve(worlds, labels, weights=weights)
                checked += 1
                if proposed[0] > exact[0]:
                    losses.append((probabilities, selected, exact, proposed))
    worst = max(losses, key=lambda x: x[3][0] / x[2][0]) if losses else None
    print(json.dumps(dict(family='OR shared, 4 bits, asymmetric product priors, unit costs',
                          checked=checked, losses=len(losses),
                          worst=(dict(prior=[str(x) for x in worst[0]], edges=worst[1],
                                      exact=str(worst[2][0]), greedy=str(worst[3][0])) if worst else None))))


def product_weight(world, probabilities):
    out = Fraction(1)
    for bit, probability in zip(world, probabilities):
        out *= probability if bit else 1 - probability
    return out


if __name__ == '__main__':
    main()
