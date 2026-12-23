from spectral import *
def ids(file):
 out={}
 for a,b,n,_ in load(file):
    for y,name in zip(T.cat([a,b],1).short().numpy(),n):
        out[hashlib.sha256(y.tobytes()).hexdigest()]=name
 return out
a=ids('train.parquet');b=ids('test.parquet')
print('train distinct, test distinct, common images, common names',len(a),len(b),len(a.keys()&b.keys()),len(set(a.values())&set(b.values())))
