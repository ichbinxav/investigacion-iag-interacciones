from choose12 import *
if __name__=='__main__':
 d,m,f,b,c,*_=features()
 bits=np.array(list(map(int,json.load(open('plans12.json'))['models']['G']['mask'])))
 if c[(bits==1)&(d['layer']==25)].sum()>0:
  from adjunct12 import evaluate_tail
 else:
  from fallback12 import evaluate_tail
 evaluate_tail()
