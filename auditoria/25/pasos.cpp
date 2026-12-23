// Auditoria 25. Comprueba afirmaciones intermedias que ningun programa anterior miraba por separado, y prueba que los controles muerden.
//  A) Paso 4: al alargar x con el bit que sale, Q-C no baja (todas las cadenas).   B) Paso 3: tope de las rho primeras posiciones.
//  C) Lema 4 y Paso 7 por separado, contra TODOS los ordenes de lectura: d ceros en cada bloque, t+d en el tramo.
//  Mutantes del adversario (mut=1..5): deben romper algo. uso: pasos n0 n1 mut
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <unordered_map>
#include <algorithm>
using namespace std; typedef unsigned u; static int pc(u a){return __builtin_popcount(a);}
struct Res{int e;u W;};
static Res regla(u x,int n,int w,int k){u q=0,T=0,F=(1u<<w)-1;int m=w-k+1;for(int s=0;s+w<=n;s++){u V=F<<s;
  while(pc(q&x&V)<k&&pc(q&~x&V)<m)q|=1u<<(31-__builtin_clz(V&~q));bool g=pc(x&V)>=k;u G=(g?x:~x)&V;while(pc(T&G)<(g?k:m))T|=1u<<(31-__builtin_clz(G&~T));}
 return {pc(q)-pc(T),q&~T};}
struct Adv{int n,w,k,d,q,r,t,g=0,mut;u F,A=0,D=0,M=0;bool art;vector<u>B;unordered_map<uint64_t,vector<char>>memo;bool roto=false;
 Adv(int n,int w,int k,int mut):n(n),w(w),k(k),mut(mut){d=w-k;q=(n-w)/(w+1);r=(n-w)%(w+1);t=r-2;F=(1u<<w)-1;art=t>=1&&t<=d-1;int nb=art?q:r<=2?q+1:q+2;
  for(int j=0;j<nb;j++)B.push_back(((1u<<(d+1))-1)<<(j*(w+1)));if(art){g=q*(w+1);A=((1u<<(t+1))-1)<<g;D=A<<(w+1);M=((1u<<(d-t))-1)<<(g+t+2);}}
 int resp(u Z,u U,int p){u P=1u<<p;int db=mut==1?d-1:d,t1=mut==2?t-1:t,d2=mut==3?d-1:mut==4?d+1:d;
  for(u b:B)if(b&P){for(int s=max(0,p-w+1);s<=p&&s+w<=n;s++)if(pc(Z&(F<<s))>=db)return 1;return 0;}
  if(!(P&(A|D|M)))return 1;bool ra=U&(A|M),rd=U&(D|M);if(ra&&rd)return 1;
  if(!ra&&!rd){if(P&M)return mut==5?1:0;return pc(Z&(P&A?A:D))<t1?0:1;}u Y=ra?D|M:A|M;return (P&Y)&&pc(Z&Y)<d2?0:1;}
 // minimo, por zona y del total, de ceros leidos al parar, sobre todos los ordenes
 const vector<char>&v(u Z,u U){uint64_t c=(uint64_t)Z<<32|U;auto it=memo.find(c);if(it!=memo.end())return it->second;vector<char>b;bool fin=true;
  for(int s=0;s+w<=n;s++){if(pc(Z&(F<<s))>d)roto=true;if(pc(U&(F<<s))<k)fin=false;}
  if(fin||roto){for(u x:B)b.push_back(pc(Z&x));if(art)b.push_back(pc(Z&(A|D|M)));b.push_back(pc(Z));}
  else for(int p=0;p<n;p++)if(!((Z|U)>>p&1)){int a=resp(Z,U,p);vector<char>o=a?v(Z,U|1u<<p):v(Z|1u<<p,U);if(b.empty())b=o;else for(size_t i=0;i<b.size();i++)b[i]=min(b[i],o[i]);}
  return memo[c]=b;}};
int main(int c,char**a){int n0=atoi(a[1]),n1=atoi(a[2]),mut=atoi(a[3]);long cad=0,mA=0,mB=0,cas=0,blo=0,mBl=0,tra=0,mTr=0,mTot=0,rot=0,ig=0;
 for(int n=n0;n<=n1;n++)for(int w=3;w<=n;w++)for(int k=2;2*k<=w+1;k++){int d=w-k;
  if(!mut)for(u x=0;x<(1u<<n);x++){Res r=regla(x,n,w,k);u y=x|(x>>(n-w)&1)<<n;cad++;if(regla(y,n+1,w,k).e<r.e)mA++;int rho=n%(w+1);if(pc(r.W&((1u<<rho)-1))>min(d,max(0,rho-1)))mB++;}
  Adv J(n,w,k,mut);int f=d*(1+J.q)+min(d,max(0,J.r-2));auto b=J.v(0,0);cas++;rot+=J.roto;for(size_t i=0;i<J.B.size();i++){blo++;mBl+=b[i]<d;}if(J.art){tra++;mTr+=b[J.B.size()]<d+J.t;}mTot+=b.back()<f;ig+=b.back()==f;}
 printf("mut%d n%d-%d casos %ld | A baja al alargar %ld, B tope rho %ld (cadenas %ld) | bloques %ld con <d ceros %ld | tramos %ld con <t+d %ld | total<f %ld, igual a f %ld | ventana con >d ceros %ld\n",mut,n0,n1,cas,mA,mB,cad,blo,mBl,tra,mTr,mTot,ig,rot);}
