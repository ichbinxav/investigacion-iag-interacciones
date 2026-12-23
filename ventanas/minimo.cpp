// Es minimo el certificado formado SOLO con posiciones leidas? Compara tres cuentas por cadena:
//  S = testigos elegidos entre lo leido (el de mas a la derecha primero); C = voraz sobre la verdad; y lema: w+1 seguidas con <= d desperdicios.
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
int main(int c,char**v){int w0=atoi(v[1]),w1=atoi(v[2]),nmax=atoi(v[3]);long tot=0,dif=0,lem=0,ult=0,prim=0;
 for(int w=w0;w<=w1;w++)for(int k=1;k<=w;k++){int m=w-k+1,d=max(k,m)-1;for(int n=w;n<=nmax;n++)for(unsigned x=0;x<(1u<<n);x++){
  unsigned q=0,S=0,T=0,F=(1u<<w)-1;auto pc=[](unsigned a){return __builtin_popcount(a);};
  for(int s=0;s+w<=n;s++){unsigned V=F<<s;int leidos=0,p=-1;
   while(pc(q&x&V)<k&&pc(q&~x&V)<m){unsigned R=V&~q;p=31-__builtin_clz(R);q|=1u<<p;leidos++;}
   int sg=pc(x&V)>=k,need=sg?k:m;unsigned G=(sg?x:~x)&V;
   while(pc(S&G)<need){unsigned R=G&q&~S;S|=1u<<(31-__builtin_clz(R));}
   while(pc(T&G)<need){unsigned R=G&~T;T|=1u<<(31-__builtin_clz(R));}
   if(leidos&&!(S>>p&1))ult++;}
  tot++;unsigned W=q&~S;if(pc(S)!=pc(T)){if(!dif++){printf("DIF w%d k%d n%d ",w,k,n);for(int i=0;i<n;i++)putchar("01"[x>>i&1]);printf(" S%d C%d\n",pc(S),pc(T));}}
  for(int j=w;j<n;j++)if(pc(W>>(j-w)&((1u<<(w+1))-1))>d)lem++;
  if(W&1)prim++;}}
 printf("w%d-%d n<=%d cadenas %ld | S distinto de C %ld | bloques que rompen el lema %ld | ultima lectura no elegida %ld | primera posicion desperdiciada %ld\n",w0,w1,nmax,tot,dif,lem,ult,prim);}
