import numpy as np,pandas as pd
a=pd.read_csv('dense.csv');b=pd.read_csv('limited.csv')
assert a[['name','method']].equals(b[['name','method']])
print((a.iloc[:,2:]-b.iloc[:,2:]).abs().max())
assert np.allclose(a.iloc[:,2:],b.iloc[:,2:],atol=1e-5)
