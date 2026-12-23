from fractions import Fraction as F
import json
def check(d):
 data=json.load(open(f'prefix{d}.json'))
 B=data['B'];assert B==16 and data['d']==d
 phi=list(map(F,data['phi']));assert min(phi)>=0 and phi[B]==0
 w=list(map(lambda u:F(u[0]),data['trees']))
 assert min(w)>0 and sum(w)==1
 worst=0
 for j in range(B+1):
    for k in range(B+1):
        extra=F(0);c=1+int(0<j<B)
        for p,(_,t) in zip(w,data['trees']):
            path=[]
            while type(t)!=int:
                a,l,r=t;assert 1<=a<=B
                path.append(a);t=l if j<a else r
            assert t==j
            if j:assert j in path
            if j<B:assert j+1 in path
            credit=sum(j<a and a<=j+k+1 for a in path)
            extra+=p*(len(path)-int(j>0)-min(d,credit))
        worst=max(worst,(extra+phi[j]-phi[k])/c)
 return worst,1+worst/d
if __name__=='__main__':
 for d in range(1,5):print(d,*check(d))
