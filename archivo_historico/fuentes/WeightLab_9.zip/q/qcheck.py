from qcore import *
s=Qwen();ids=np.load('cal7.npy')[:1,:17];x=s.embed(ids)
y,c=s.block(x,0,True);g=np.random.default_rng(42).standard_normal(y.shape,dtype='f');d=np.random.default_rng(99).standard_normal(x.shape,dtype='f');dx=s.backward(g,c)
eps=.0005;f1=s.block(x+eps*d,0);f2=s.block(x-eps*d,0);a=float((g*(f1-f2)).sum()/(2*eps));b=float((dx*d).sum());print('VJP',a,b,abs(a-b)/max(abs(a),abs(b),1),flush=True);assert abs(a-b)/max(abs(a),abs(b),1)<.02
