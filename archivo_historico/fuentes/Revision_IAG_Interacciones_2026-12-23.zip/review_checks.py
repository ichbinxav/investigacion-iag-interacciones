"""Independent checks of the repository's existing window formulas; no reserved data."""
from functools import lru_cache
import json, pathlib

def check(n,w,k):
    full=(1<<n)-1
    windows=[((1<<w)-1)<<i for i in range(n-w+1)]
    def decided(a,b):
        return all((a&m).bit_count()>=k or (b&m).bit_count()>=w-k+1 for m in windows)
    certificates=[]
    subsets=sorted(range(1<<n),key=int.bit_count)
    for x in range(1<<n):
        certificates.append(next(s.bit_count() for s in subsets if decided(s&x,s&(~x)&full)))
    @lru_cache(None)
    def mincert(a,b):
        unseen=full^(a|b)
        if not unseen:return certificates[a]
        j=unseen&-unseen
        return min(mincert(a|j,b),mincert(a,b|j))
    @lru_cache(None)
    def optimal(a,b):
        if decided(a,b):return (a|b).bit_count()-mincert(a,b)
        unseen=full^(a|b); costs=[]
        while unseen:
            j=unseen&-unseen;unseen^=j
            costs.append(max(optimal(a|j,b),optimal(a,b|j)))
        return min(costs)
    worst=0
    for x in range(1<<n):
        a=b=0
        for m in windows:
            while (a&m).bit_count()<k and (b&m).bit_count()<w-k+1:
                rem=m&~(a|b);j=1<<(rem.bit_length()-1)
                if x&j:a|=j
                else:b|=j
        worst=max(worst,(a|b).bit_count()-certificates[x])
    d=max(w-k,k-1);q,r=divmod(n-w,w+1)
    formula=d*(1+q)+(min(d,max(0,r-2)) if 1<k<w else 0)
    return {'n':n,'w':w,'k':k,'formula':formula,'optimal':optimal(0,0),'right_rule':worst}

if __name__=='__main__':
    rows=[check(n,w,k) for n in range(1,8) for w in range(1,n+1) for k in range(1,w+1)]
    mismatches=[x for x in rows if len({x['formula'],x['optimal'],x['right_rule']})>1]
    result={'cases':len(rows),'max_n':7,'mismatches':mismatches,'rows':rows}
    target=pathlib.Path(__file__).with_name('window_check_results.json');target.write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
