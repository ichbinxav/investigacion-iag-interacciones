import time,numpy as np
r=np.random.default_rng(0); A=r.random((300,300)); o=[]
for _ in range(25):
    t=time.process_time()
    for _ in range(12): (A@A).sum(); np.sort(A,axis=1)
    o.append(time.process_time()-t); time.sleep(.3)
o=np.array(o); print('mismo trabajo, 25 veces: segundos de CPU min/mediana/max',o.min().round(4),np.median(o).round(4),o.max().round(4),'max/min',(o.max()/o.min()).round(2))
