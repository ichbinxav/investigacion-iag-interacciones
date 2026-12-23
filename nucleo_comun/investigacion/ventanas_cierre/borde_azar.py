import sys,time;sys.path.insert(0,'../ventanas_azar')
import juego as J
t=time.time()
for w,ns in ((2,(2,3,4,5,6)),(3,(3,4,5,6)),(4,(4,5,6)),(5,(5,6))):
    for n in ns:
        if time.time()-t>45: sys.exit('corte')
        z=J.azar(n,w,1);q=(n+1)//(w+1);print(f'k1 w{w} n{n} azar {z:.5f} inf {q*(w-1)/2} det {q*(w-1)}',flush=True)
