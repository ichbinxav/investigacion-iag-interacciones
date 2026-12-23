// Arbitro: valor inferior del bloque de k con los pesos guardados; otro algoritmo: guarda la lista de preguntas del historial y evalua el exceso en la hoja
// con todas las marcas (dual de Teorema 3), sin contar nada por el camino. Estado = conjunto de cadenas + preguntas utiles ordenadas.
#include <cstdio>
#include <cstdlib>
#include <map>
#include <vector>
#include <algorithm>
#include <ctime>
using namespace std;typedef unsigned __int128 U;typedef long long ll;int k;ll w[128];U in_[8][8];map<pair<U,vector<char>>,ll> M;
// clave: conjunto + multiconjunto de "no" (a,b). Los "si" con >=2 unos se suman como coste inmediato sobre los pesos.
ll go(U s,vector<char> no){ll tot=0;int una=-1,cnt=0;for(int x=0;x<1<<k;x++)if(s>>x&1){tot+=w[x];una=x;cnt++;}
 if(!tot)return 0;if(cnt==1){ll e=0;int i=0;while(i<k){if(una>>i&1){i++;continue;}int j=i;while(j<k&&!(una>>j&1))j++;int best=0;for(int t=i;t<j;t++){int r=0;for(char q:no){int a=q/8,b=q%8;if(a>=i&&b<j&&!(a<=t&&t<=b))r++;}best=max(best,r);}e+=best;i=j;}return e*w[una];}
 auto key=make_pair(s,no);auto it=M.find(key);if(it!=M.end())return it->second;ll m=1ll<<62;
 for(int a=0;a<k;a++)for(int b=a;b<k;b++){U y=s&in_[a][b],n=s&~in_[a][b];if(!y||!n)continue;ll v=0;int mask=((1<<(b-a+1))-1)<<a;for(int x=0;x<1<<k;x++)if((y>>x&1)&&__builtin_popcount(x&mask)>1)v+=w[x];
  if(v>=m)continue;v+=go(y,no);if(v>=m)continue;vector<char> z=no;z.push_back(a*8+b);sort(z.begin(),z.end());v+=go(n,z);if(v<m)m=v;}
 return M[key]=m;}
int main(int c,char**v){k=atoi(v[1]);for(int x=0;x<1<<k;x++)w[x]=atoll(v[2+x]);for(int a=0;a<k;a++)for(int b=a;b<k;b++){in_[a][b]=0;for(int x=0;x<1<<k;x++)if(x&(((1<<(b-a+1))-1)<<a))in_[a][b]|=(U)1<<x;}
 U s=0;for(int x=0;x<1<<k;x++)s|=(U)1<<x;ll r=go(s,{});ll d=0;for(int x=0;x<1<<k;x++){int C=__builtin_popcount(x)+1;for(int i=0;i<k;i++)if(!(x>>i&1)&&(i==0||(x>>(i-1)&1)))C++;d+=w[x]*C;}
 printf("k=%d num=%lld den=%lld valor=%.12f estados=%zu t=%.1f\n",k,r,d,(double)r/d,M.size(),(double)clock()/CLOCKS_PER_SEC);}
