// Auditoria 25. sweep.cpp (tablas de n=15..17) calcula C con el certificado voraz, cuya minimalidad es el Paso 1 de la prueba.
// Aqui se compara ese C con otro metodo sin voraz: diferencias P[i] (caminos mas largos), en TODAS las cadenas y todos los (w,k).
// Ademas: peor exceso de LEERLO TODO = n - min C, contra la formula c*d+min(d,rho), n=c*w+rho.   uso: certificado n w0 w1
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std; typedef unsigned u;
static int voraz(u x,int n,int w,int k){u S=0,F=(1u<<w)-1;int m=w-k+1;for(int s=0;s+w<=n;s++){u V=F<<s;bool g=__builtin_popcount(x&V)>=k;u G=(g?x:~x)&V;int f=(g?k:m)-__builtin_popcount(S&G);u R=G&~S;while(f-->0){u b=1u<<(31-__builtin_clz(R));S|=b;R^=b;}}return __builtin_popcount(S);}
static int caminos(u x,int n,int w,int need){int P[33]={0};u F=(1u<<w)-1;for(bool c=true;c;){c=false;
  for(int i=1;i<=n;i++){int v=P[i-1];if(i>=w&&__builtin_popcount(x>>(i-w)&F)>=need)v=max(v,P[i-w]+need);if(v>P[i]){P[i]=v;c=true;}}
  for(int i=n;i>=1;i--){int v=P[i]-int(x>>(i-1)&1);if(v>P[i-1]){P[i-1]=v;c=true;}}}return P[n]-P[0];}
int main(int c,char**v){int n=atoi(v[1]),w0=atoi(v[2]),w1=min(n,atoi(v[3]));long tot=0,dif=0,casos=0,malL=0;u M=(1u<<n)-1;
 for(int w=w0;w<=w1;w++)for(int k=2;2*k<=w+1;k++){int m=w-k+1,d=m-1,mn=99;casos++; // k>m es lo mismo cambiando ceros y unos
  for(u x=0;x<=M;x++){int a=voraz(x,n,w,k),b=caminos(x,n,w,k)+caminos(~x&M,n,w,m);tot++;dif+=a!=b;mn=min(mn,b);}
  if(n-mn!=(n/w)*d+min(d,n%w)){malL++;printf("L distinto n%d w%d k%d %d\n",n,w,k,n-mn);}}
 printf("n%d w%d-%d casos(k<=m) %ld cadenas %ld | voraz distinto de caminos %ld | leerlo todo: formula falla %ld\n",n,w0,w1,casos,tot,dif,malL);}
