from core import *
import itertools
m=train([]);count=0
for n in range(1,8):
    for bits in itertools.product((0,1),repeat=n):
        x=list(bits)
        for f in (1,2):
            def explore(flips):
                global count
                y,a,b,_=execute(x,m,flips,f)
                assert y==x
                count+=1
                if len(flips)<f:
                    for p in range(flips[-1]+1 if flips else 0,b):explore(flips+(p,))
            explore(())
print(count)
