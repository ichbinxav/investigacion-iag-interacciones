// Desperdicio en las j primeras posiciones (lectura final) frente a g(j)=d*floor(j/(w+1))+min(d,max(0,j mod (w+1) -1))
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;
int main(int c,char**v){int w0=atoi(v[1]),w1=atoi(v[2]),nmax=atoi(v[3]);
 for(int w=w0;w<=w1;w++)for(int k=2;k<w;k++){int m=w-k+1,a=min(k,m),d=w-a;auto g=[&](int j){return d*(j/(w+1))+min(d,max(0,j%(w+1)-1));};
  for(int n=nmax;n<=nmax;n++){vector<int>mp(n+1,-1),ma(n+1,-1);vector<string>ep(n+1),ea(n+1);long noSub=0;
  for(unsigned x=0;x<(1u<<n);x++){vector<char>q(n,0),s1(n,0);bool allpos=true;
   for(int s=0;s+w<=n;s++){int u=0,z=0;for(int i=s;i<s+w;i++)if(q[i]){if(x>>i&1)u++;else z++;}
     for(int i=s+w-1;u<k&&z<m;i--)if(!q[i]){q[i]=1;if(x>>i&1)u++;else z++;}
     int un=0;for(int i=s;i<s+w;i++)un+=x>>i&1;int sg=un>=k,need=sg?k:m,h=0;if(!sg)allpos=false;for(int i=s;i<s+w;i++)if(s1[i]&&int(x>>i&1)==sg)h++;
     for(int i=s+w-1;h<need;i--)if(!s1[i]&&q[i]&&int(x>>i&1)==sg){s1[i]=1;h++;}}
   int acc=0;for(int j=1;j<=n;j++){acc+=q[j-1]-s1[j-1];if(acc>ma[j]){ma[j]=acc;string t;for(int i=0;i<n;i++)t+=(x>>i&1)?(q[i]?'1':'i'):(q[i]?'0':'o');ea[j]=t;}if(allpos&&acc>mp[j]){mp[j]=acc;string t;for(int i=0;i<n;i++)t+=(x>>i&1)?(q[i]?'1':'i'):(q[i]?'0':'o');ep[j]=t;}}}
  printf("w%d k%d m%d n%d\n  g  ",w,k,m,n);for(int j=1;j<=n;j++)printf("%3d",g(j));printf("\n  pos");for(int j=1;j<=n;j++)printf("%3d",mp[j]);printf("\n  tod");for(int j=1;j<=n;j++)printf("%3d",ma[j]);puts("");
  for(int j=1;j<=n;j++)if(ma[j]>g(j)){printf("   exceso en j=%d: %s\n",j,ea[j].c_str());break;}
  for(int j=1;j<=n;j++)if(mp[j]>g(j)){printf("   exceso solo positivas j=%d: %s\n",j,ep[j].c_str());break;}
 }}}
