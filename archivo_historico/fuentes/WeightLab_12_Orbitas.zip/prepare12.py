from env12 import *
def grams(x):return {row[i:i+8].tobytes() for row in x for i in range(len(row)-7)}
def sample():
 cal=np.load('cal7.npy');test=np.load('test7.npy');extra=np.load('extra.npy')
 allgrams=grams(cal)|grams(test)|grams(extra)
 other=np.load('reserve_source.npy')
 rows=[]
 for i in np.random.default_rng(20261221).permutation(len(other)):
  if grams(other[i:i+1])&allgrams:continue
  rows.append(int(i));allgrams|=grams(other[i:i+1])
  if len(rows)==4:break
 assert len(rows)==4
 np.save('hold12.npy',other[rows])
 print('reserved calibration check',rows)
if __name__=='__main__':sample()
