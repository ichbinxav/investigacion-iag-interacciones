import sys; sys.path.insert(0,sys.argv[1])
from induction import source
from grow import instantiate
m=dict(arity={'n':0,'c':1},dir=1,views=[()],rules={'n':[(0,)],'c':[(1,0)]})
f=instantiate(source(m).replace('stack.pop','stack.pop')) if 0 else None
ns={}; exec(source(m),ns); print(ns['execute']((('n',''),('c','a'),('c','b'),('c','c'))))
