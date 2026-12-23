from run import *
from scipy.io import loadmat
a=loadmat('Indian_pines_corrected.mat')['indian_pines_corrected']
print(a.shape)
# Stress test only. Treat 13 consecutive channels as slots, without wavelength matching.
v=T.tensor(np.stack([a[i:i+64,j:j+64,k:k+13] for i in [0,64] for j in [0,64] for k in range(0,195,13)]).astype('float32')).permute(0,3,1,2).contiguous()
x=v[:,1:4];y=v[:,[0,4,5,6,7,8,9,10,11,12]]
with T.no_grad():
 q=sense(y);p=predict(read('xl47'),q)
 for k,r in [('full',read('net256')(x,q[-1])),('base',p),('adaptive',adapt(p,y,'auto')),('fixed',adapt(p,y,'fixed'))]:
    print(k,*[z.mean().item() for z in stats(r,y)])
