import csv,numpy as np
from pathlib import Path
from experiment import blocks
from engine import *
from bench import cost,tariffs
def main():
 with open('extra.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','pos','method','calls','bits','volume','or','count','weighted'])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   for b,x,y in blocks(f):
    r=list(range(128));s=np.argsort(x,kind='stable').tolist()
    for j,(m,o,h) in enumerate([(m,o,h) for m in ['moment4','moment6','moment8','moment12','moment16'] for o in [r,s] for h in [128]]+ [('moment6',s,64),('moment8',s,64)]):
     O=Oracle(simulated(y));z=recover(O,o,m,h);assert z==y
     wr.writerow([f.stem,b,y.bit_count(),15+j,*O.stats()])
   stream.flush()
if __name__=='__main__':main()
