from prepare import *
from controller32 import ResidualController
from engine import Oracle,simulated,recover
from residual import real_read
import resource,time
data=batch()
for method in sys.argv[1:]:
 t=time.perf_counter();u=time.process_time()
 q=bits=err=0
 for name,rows in data:
    c=ResidualController()
    for b,x,y in rows:
        if method=='residual':
            z,m=c.acquire(x,real_read(y));q+=m['calls'];bits+=m['bits']
        else:
            order=np.argsort(x,kind='stable').tolist()
            O=Oracle(simulated(y));z=recover(O,order,method);q+=O.calls;bits+=O.bits
        err+=(y^z).bit_count()
 print(method,round(time.perf_counter()-t,6),round(time.process_time()-u,6),q,bits,err,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
