from model import *
from pathlib import Path
import resource
def teacher(n,folder):
 m=Model(n,'fp');ids=np.load('cal.npy')[:6 if n==1000 else 12]
 def capture(l,x):
    np.save(folder/f'{n}_t{l}.npy',x)
    print(n,l,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    return x
 m.adjust=capture
 m.hidden(ids)
if __name__=='__main__':
 for n in sys.argv[2:]:teacher(int(n),Path(sys.argv[1]))
