"""Minimum *offline* certificate by constraint generation; not an online optimum.
Oracle(S) returns None if S certifies the answer, or a nonempty set of
query IDs that differ in a compatible counterexample. No exhaustive enumeration
of alternatives by this solver; the oracle must be exact for its domain.
"""
from functools import lru_cache

def hitting_set(clauses):
    # Simplify: supersets are redundant; if A⊂B, hitting A hits B.
    fs=sorted(set(map(frozenset,clauses)),key=lambda a:(len(a),tuple(sorted(a))))
    reduced=[]
    for f in fs:
        if not f:raise ValueError('infeasible certificate')
        if not any(g<=f for g in reduced):reduced.append(f)
    @lru_cache(None)
    def solve(state):
        if not state:return ()
        pivot=min(state,key=lambda f:(len(f),tuple(sorted(f))))
        best=None
        for i in sorted(pivot):
            nxt=tuple(f for f in state if i not in f)
            cand=tuple(sorted((i,)+solve(nxt)))
            if best is None or (len(cand),cand)<(len(best),best):best=cand
        return best
    return solve(tuple(reduced))

def minimum_certificate(n,oracle):
    """Min cardinality, tie by ID tuple. Counts oracle calls and witness constraints."""
    clauses=[];calls=0
    while True:
        S=hitting_set(clauses);D=oracle(frozenset(S));calls+=1
        if D is None:return dict(certificate=S,calls=calls,clauses=len(clauses))
        D=frozenset(D)
        if not D or any(not isinstance(i,int) or not 0<=i<n for i in D) or D.intersection(S):
            raise ValueError('oracle broke its contract')
        clauses.append(D)
