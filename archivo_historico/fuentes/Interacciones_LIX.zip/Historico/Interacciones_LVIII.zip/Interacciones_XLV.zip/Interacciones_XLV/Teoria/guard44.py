"""Executable randomized prefix-tree strategy for 128 positions, OR width 16."""
from replay import choose
import random,json
from core import complete
from fractions import Fraction as F
def run(n,d,tree,read):
    discovered=[];history=[]
    def ask(i,j):
        assert 0<=i<j<=n and j-i<=16
        b=read(i,j);history.append((i,j,b));return b
    def fallback():
        # One error spent. Discount minority reports after each recovered position.
        r=d-2
        assert r>=0
        out=[]
        for i in range(n):
            votes=[0,0]
            while max(votes)<=r:votes[ask(i,i+1)]+=1
            r-=min(votes)
            out.append(int(votes[1]>votes[0]))
        return out
    while len(discovered)<n:
        i=len(discovered);t=tree
        while type(t)!=int:
            a,l,r=t;t=l if ask(i,min(i+a,n)) else r
        if t==16:discovered.extend([0]*min(16,n-i))
        elif i+t>=n:return fallback()
        else:discovered.extend([0]*t+[1])
    if any(int(any(discovered[i:j]))!=b for i,j,b in history):return fallback()
    for i,j,b in list(complete(discovered,history,d-1)):
        if ask(i,j)!=b:return fallback()
    return discovered
