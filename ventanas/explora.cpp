// Programa nuevo (no copia ventanas.cpp ni ciclo.cpp): recorre todas las cadenas, simula la regla y calcula el certificado
// por separado para unos y ceros. Lista las cadenas con peor exceso.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;
int main(int c,char**v){int w0=atoi(v[1]),w1=atoi(v[2]),nmax=atoi(v[3]),show=atoi(v[4]);long pares=0;int mal=0;
 for(int w=w0;w<=w1;w++)for(int k=2;2*k<=w+1;k++){int m=w-k+1,d=m-1;for(int n=w;n<=nmax;n++){int best=-1;vector<string>ej;long cu=0;
  for(unsigned x=0;x<(1u<<n);x++){vector<char>q(n,0),s1(n,0);int Q=0,C=0;
   for(int s=0;s+w<=n;s++){int u=0,z=0;for(int i=s;i<s+w;i++)if(q[i]){if(x>>i&1)u++;else z++;}
     for(int i=s+w-1;u<k&&z<m;i--)if(!q[i]){q[i]=1;Q++;if(x>>i&1)u++;else z++;}
     int un=0;for(int i=s;i<s+w;i++)un+=x>>i&1;int sg=un>=k,need=sg?k:m,h=0;for(int i=s;i<s+w;i++)if(s1[i]&&int(x>>i&1)==sg)h++;
     for(int i=s+w-1;h<need;i--)if(!s1[i]&&int(x>>i&1)==sg){s1[i]=1;C++;h++;}}
   int e=Q-C;pares++;if(e>best){best=e;ej.clear();cu=0;}if(e==best){cu++;if((int)ej.size()<show){string t;for(int i=0;i<n;i++)t+=(x>>i&1)?'1':'0';t+=" ";for(int i=0;i<n;i++)t+=q[i]?'r':'.';ej.push_back(t);}}}
  int qq=(n-w)/(w+1),r=(n-w)%(w+1),f=d*(1+qq)+min(d,max(0,r-2));if(f!=best)mal++;
  if(show||f!=best){printf("w%d k%d m%d n%d t%d G%d f%d num%ld\n",w,k,m,n,n-w,best,f,cu);for(auto&e:ej)printf("    %s\n",e.c_str());}}}
 printf("pares %ld discrepancias %d\n",pares,mal);}
