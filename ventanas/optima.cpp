// Adversario de la Parte II, escrito desde el enunciado. Calcula el MENOR numero de ceros que puede forzar contra cualquier orden de lectura
// (memoria sobre estados conocidos) y comprueba que ninguna ventana pasa de d ceros y que al parar todas tienen k unos.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cstdint>
using namespace std; typedef uint32_t u;
struct J{int n,w,k,m,d,q,r,t,g;u F;vector<u> bloq;bool art=false;u FA1=0,FD1=0,M=0;unordered_map<uint64_t,int> memo;bool roto=false;
 static int pc(u a){return __builtin_popcount(a);}
 J(int n,int w,int k):n(n),w(w),k(k){m=w-k+1;d=m-1;q=(n-w)/(w+1);r=(n-w)%(w+1);F=(1u<<w)-1;t=r-2;art=t>=1&&t<=d-1;int nb=art?q:(r<=2?q+1:q+2);
  for(int j=0;j<nb;j++)bloq.push_back(((1u<<m)-1)<<(j*(w+1)));
  if(art){g=q*(w+1);FA1=((1u<<(t+1))-1)<<g;FD1=((1u<<(t+1))-1)<<(g+w+1);M=((1u<<(d-t))-1)<<(g+t+2);}
  for(u b:bloq)if(b>>n)roto=true;if(art&&(FD1>>n||g+w+2+t!=n))roto=true;}
 int resp(u Z,u U,int p){u P=1u<<p;for(u b:bloq)if(b&P){for(int s=max(0,p-w+1);s<=p&&s+w<=n;s++)if(pc(Z&(F<<s))>=d)return 1;return 0;}
  if(art&&(P&(FA1|FD1|M))){bool ra=U&(FA1|M),rd=U&(FD1|M);if(ra&&rd)return 1;if(!ra&&!rd){if(P&M)return 0;u X=(P&FA1)?FA1:FD1;return pc(Z&X)<t?0:1;}u Y=ra?(FD1|M):(FA1|M);if(!(P&Y))return 1;return pc(Z&Y)<d?0:1;}
  return 1;}
 int v(u Z,u U){bool fin=true;for(int s=0;s+w<=n;s++){if(pc(Z&(F<<s))>d)roto=true;if(pc(U&(F<<s))<k)fin=false;}if(fin)return pc(Z);
  uint64_t c=(uint64_t)Z<<32|U;auto it=memo.find(c);if(it!=memo.end())return it->second;int b=99;
  for(int p=0;p<n;p++)if(!((Z|U)>>p&1)){int a=resp(Z,U,p);b=min(b,a?v(Z,U|1u<<p):v(Z|1u<<p,U));}
  return memo[c]=b;}};
int main(int c,char**a){int n0=atoi(a[1]),n1=atoi(a[2]);int casos=0,mal=0,art=0;size_t mx=0;
 for(int n=n0;n<=n1;n++)for(int w=3;w<=n;w++)for(int k=2;2*k<=w+1;k++){J j(n,w,k);int f=j.d*(1+j.q)+min(j.d,max(0,j.r-2));int g=j.v(0,0);casos++;art+=j.art;mx=max(mx,j.memo.size());if(g<f||j.roto){mal++;printf("FALLO n%d w%d k%d fuerza %d formula %d roto %d\n",n,w,k,g,f,j.roto);}}
 printf("n %d-%d casos %d (con tramo adaptativo %d) fallos %d, estados max %zu\n",n0,n1,casos,art,mal,mx);}
