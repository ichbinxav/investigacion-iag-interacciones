import itertools, random, statistics
# Ideal noiseless identification of a pure computational-basis state.
# Hypothesis family: 8-bit strings satisfying a known parity constraint.
N=8
H=[h for h in itertools.product((0,1),repeat=N) if sum(h)%2==0]
def identify(target):
    candidates=H[:]; used=[]
    while len(candidates)>1:
        a=max((i for i in range(N) if i not in used),key=lambda i:min(sum(h[i] for h in candidates),sum(1-h[i] for h in candidates)))
        used.append(a); candidates=[h for h in candidates if h[a]==target[a]]
    assert candidates==[target]
    return len(used)
counts=[identify(h) for h in H]
print('Hypotheses:',len(H),'Correct:',len(counts),'Mean measurements:',statistics.mean(counts),'Full scan:',N,'Savings:',1-statistics.mean(counts)/N)
