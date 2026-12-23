"""Independent, deterministic extension of the exact OR search."""
from itertools import combinations, product
from experimento_decisiones import solve
import json


def run(n, task_sizes, edge_sizes, cap=None):
    worlds = tuple(product((0, 1), repeat=n))
    edges = [s for k in edge_sizes for s in combinations(range(n), k)]
    failures = []
    examined = 0
    for k in task_sizes:
        for selected in combinations(edges, k):
            if len(set().union(*map(set, selected))) != n:
                continue
            labels = tuple(tuple(int(any(w[i] for i in e)) for e in selected) for w in worlds)
            optimum, proposed = solve(worlds, labels)
            examined += 1
            if proposed[0] > optimum[0]:
                failures.append((selected, optimum, proposed))
            if cap and examined >= cap:
                break
        if cap and examined >= cap:
            break
    worst = max(failures, key=lambda x: x[2][0] / x[1][0]) if failures else None
    return dict(n=n, task_sizes=task_sizes, edge_sizes=edge_sizes, examined=examined,
                failures=len(failures), worst=(dict(edges=worst[0], exact=str(worst[1][0]),
                candidate=str(worst[2][0])) if worst else None))


if __name__ == '__main__':
    print(json.dumps(run(5, (2, 3), (1, 2, 3))))
    print(json.dumps(run(6, (3, 4), (2,), cap=500)))
