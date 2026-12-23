from itertools import product
import math
def model(z,levels,eps):
    s=math.floor(2*eps)+1
    k=((levels-1)//s+1).bit_length()-1
    if not k:raise ValueError()
    return [(s*sum(b<<i for i,b in enumerate(z[j:j+k])),min(k,len(z)-j),s) for j in range(0,len(z),k)]
count=0
for levels,eps in product([2,4,8,16,32],[0,.49,.5,1.1]):
 for x in product([0,1],repeat=8):
    try: q=model(x,levels,eps)
    except ValueError:continue
    for e in (-eps,eps):
        y=[]
        for v,k,s in q:
            assert v<levels
            y.extend((round((v+e)/s)>>i)&1 for i in range(k))
        assert tuple(y)==x;count+=1
print(count)
