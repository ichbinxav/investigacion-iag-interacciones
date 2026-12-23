import numpy as np
s=np.load('head_results.npz')
a=np.load('../wl/scores19.npz')
j=np.argmin(abs(a['factor']-1))
assert abs(a['factor'][j]-1)<1e-5
err=np.max(abs(a['loss'][0,j]-s['loss'][0,216:]))
print('max historical loss error',err)
assert err<.001
