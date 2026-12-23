from source16 import *
def grab(j):
 i,a,b,p=emb(j);fetch((i,a,b,'/tmp/'+p))
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(grab,range(13,19)))
