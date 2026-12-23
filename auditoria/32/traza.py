"Sigue las iteraciones de escala del codec actual en float64 para los dos grupos distintos: donde se separan"
import sys;import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import numpy as np,comp,weights
st=weights.ST(weights.BASE);rng=np.random.default_rng(0);W=st.get('model.layers.12.self_attn.q_proj.weight');sc=comp.escala_col(rng.lognormal(0,1,896));X=np.ascontiguousarray(W*sc,'f').reshape(-1,128);CO=comp.ref.COSET
def vit(a,s,lut):
 d=[0]+[np.inf]*3;P=[]
 for v in a:
  nd=[np.inf]*4;q=[None]*4
  for p in range(4):
   for u in(0,1):
    k=CO[p][u];J=np.arange(k,len(lut),4);e=(v-s*lut[J])**2;j=J[e.argmin()];t=(p&1)*2+u
    if d[p]+e.min()<nd[t]:nd[t]=d[p]+e.min();q[t]=(p,j)
  d=nd;P.append(q)
 t=int(np.argmin(d));r=[]
 for q in P[::-1]:p,j=q[t];r.append(lut[j]);t=p
 return np.array(r[::-1],'f8')
for b,g in((2,3101),(4,4940)):
 lut=comp.ref.table(b).astype('f8');a=comp.rotar(X[g][None])[0].astype('f8');s0=np.sqrt((a*a).mean());s=float(np.float16(s0));u=lambda x:(x/2.0**(np.floor(np.log2(x))-10))%1;print(b,g,'escala inicial exacta %.8f, resto en ulp FP16 %.4f'%(s0,u(s0)))
 for it in range(4):
  r=vit(a,s,lut);n=(a@r)/(r@r);print('  it',it,'escala %.8f'%s,'error %.8f'%(((a-s*r)**2).sum()/(a@a)),'siguiente exacta %.9f resto en ulp %.5f'%(n,u(n)));n=float(np.float16(n))
  if n==s:break
  s=n
