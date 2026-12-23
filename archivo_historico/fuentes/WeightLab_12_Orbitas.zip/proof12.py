"""Small exact checks for Ley12.md. Python 3.10+ and standard library only."""
from fractions import Fraction as Q
from itertools import product


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def objective(choice, base):
    cost, d, g = 0, 0, base
    for c, e, h in choice:
        cost, d, g = cost+c, d+e, add(g, h)
    return cost, d+dot(g, g), g


def bound(groups, choice, budget, base, price, v):
    cost, value, g = objective(choice, base)
    assert cost <= budget and price >= 0
    assert all(o in row for o, row in zip(choice, groups, strict=True))

    def charge(option):
        c, d, h = option
        return d+2*dot(v, h)+price*c

    dual = 2*dot(v, base)-dot(v, v)-price*budget
    gap = sum((x-y)**2 for x, y in zip(g, v, strict=True))+price*(budget-cost)
    for row, pick in zip(groups, choice, strict=True):
        best = min(map(charge, row))
        dual += best
        gap += charge(pick)-best
    assert gap == value-dual and gap >= 0
    return dual


def test():
    # 2.5 to 3.5 or 4 bits, each stripe has 16 parameters.
    z = (0, 0)
    menu = [[(5, 4, z), (7, 1, z)], [(5, Q(32, 7), z), (8, Q(4, 7), z)]]
    feasible = [s for s in product(*menu) if objective(s, z)[0] <= 13]
    assert Q(3, 2) > Q(4, 3)
    best = min(feasible, key=lambda s: objective(s, z)[1])
    assert best == (menu[0][0], menu[1][1])
    assert objective(best, z)[1] == Q(32, 7)
    assert max(bound(menu, best, 13, z, p, z) for p in (0, Q(4, 3), Q(3, 2))) == Q(89, 21)
    # A smaller local error can increase the squared norm of the sum.
    assert (1-Q(7, 8))**2 == Q(1, 64) < (Q(1, 2)-Q(7, 8))**2 == Q(9, 64)
    for x in range(-9, 10):
        total = (Q(x, 8), Q(2, 5))
        after = add(total, (-Q(1, 2), 0))
        assert (dot(total, total) > dot(after, after)) == (total[0] > Q(1, 4))
    # Enumerate feasible choices and compare lower bounds with exact optima.
    menu = [[(2, 1, (1, -1)), (5, 0, (0, -1))],
            [(3, 0, (-1, 1)), (4, 0, (0, 0)), (7, 0, (0, 2))],
            [(1, Q(1, 3), (-1, 0)), (3, 0, (1, -2))]]
    base = (Q(1, 7), Q(-2, 3))
    checks = 0
    for budget in range(6, 16):
        rows = [s for s in product(*menu) if objective(s, base)[0] <= budget]
        optimum = min(objective(s, base)[1] for s in rows)
        for choice in rows:
            _, cost, g = objective(choice, base)
            for price, v in product((0, Q(1, 5), 1, 4), (z, base, g)):
                assert bound(menu, choice, budget, base, price, v) <= optimum <= cost
                checks += 1
    print(f"OK. Dos contraejemplos, 19 casos de signo y {checks} cotas duales exactas.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Habilitar las aserciones de Python.")
    test()
