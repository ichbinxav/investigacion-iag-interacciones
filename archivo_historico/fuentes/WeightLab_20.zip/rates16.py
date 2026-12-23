from source16 import *
n=sum(b-a for i,a,b,s in info.values())//2
assert n==7615616512
def rate(name):
 sizes={};count=0
 for k,(i,a,b,s) in info.items():
  m=(b-a)//2
  if len(s)==1:q=16
  elif name=='bf16':q=16
  elif name=='q4':q=4
  elif 'embed_tokens' in k:q=2
  elif 'lm_head' in k:q=3
  else:
   l=int(k.split('.')[2])
   q=4 if l<4 and name!='low' else 3 if 'v_proj' in k or ('o_proj' in k and l<16) else 2
  sizes[q]=sizes.get(q,0)+m
  count+=m*q//8+(2*m//128 if q!=16 else 0)
 return count+65536,sizes
if __name__=='__main__':
 for name in ['bf16','q4','low','protected']:
  count,sizes=rate(name);print(name,count,sizes,8*count/n,'margin',n*5//16-count)
