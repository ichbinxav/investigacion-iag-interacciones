from collections import deque
P3 = [(1, 1), (2, 0), (3, 0)]; M = [(9, 0), (4, 0), (2, 2)]
def _b(ops, p):
    d = {(1, 0): ()}; q = deque([(1, 0)])
    while q:
        a, b = q.popleft()
        for g in ops:
            t = (g[0]*a % p, (g[0]*b+g[1]) % p)
            if t not in d: d[t] = d[(a, b)]+(g,); q.append(t)
    return d
def bfs_prog(p): return _b(P3, p), _b(P3+M, p)
