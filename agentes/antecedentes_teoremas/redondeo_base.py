def anticadenas(m,masks=None):
 M=masks or list(range(1,1<<m));full=(1<<m)-1
 def rec(i,Q,u):
  if i==len(M):
   if u==full:yield tuple(Q)
   return
  yield from rec(i+1,Q,u);q=M[i]
  if all(q&p not in(p,q) for p in Q):yield from rec(i+1,Q+[q],u|q)
 return rec(0,[],0)
