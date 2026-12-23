import cProfile,pstats,io
from experiment import blocks
from controller32 import ResidualController
from residual import real_read
from pathlib import Path
batch=[list(blocks(f)) for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz'))]
def main():
 k=0
 for bb in batch:
  c=ResidualController()
  for b,x,y in bb:
   z,m=c.acquire(x,real_read(y));assert z==y
   k+=m['calls']
 print(k)
pr=cProfile.Profile();pr.runcall(main)
pstats.Stats(pr).strip_dirs().sort_stats('tottime').print_stats(28)
pstats.Stats(pr).strip_dirs().sort_stats('cumtime').print_stats(25)
