#include<cstdio>
#include<algorithm>
using namespace std;
int main(){for(int n=2;n<=19;n++)for(int w=2;w<=n;w++)for(int k=1;k<=(w+1)/2;k++){
 int best=-1,ex=0,d=w-k,r=(n-w)%(w+1),f=d*((n+1)/(w+1))+(k==1?0:min(d,max(0,r-2)));
 for(int x=0;x<(1<<n);x++){
 int m=0,c=0;
 for(int u=(1<<w)-1;u<(1<<n);u<<=1){
 bool yes=__builtin_popcount(u&x)>=k;int b=yes?x:~x,t=yes?k:w-k+1;
 while(__builtin_popcount(u&c&b)<t)c|=1<<(31-__builtin_clz(u&b&~c));
 while(__builtin_popcount(u&m&b)<t)m|=1<<(31-__builtin_clz(u&~m));
 }
 int v=__builtin_popcount(m)-__builtin_popcount(c);if(v>best)best=v,ex=x;
 }
 printf("%d,%d,%d,%d,%d,%d\n",n,w,k,best,f,ex);
}}
