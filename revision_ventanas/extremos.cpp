// Revision aparte (23-12-2026). No usa el certificado voraz, ni los lemas, ni el adversario de la demostracion.
// Estado en base 3 (0 y 1 = leido, 2 = sin leer). A) C(x) por fuerza bruta: menor subestado de x que decide todas las ventanas.
// B) R(n): mejor algoritmo posible (minimax exacto). C) G(n): regla de la derecha sobre todas las cadenas. Compara con la formula.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
using namespace std; typedef unsigned u; typedef unsigned char B;
int main(int c,char**v){int n0=atoi(v[1]),n1=atoi(v[2]);long casos=0,mR=0,mG=0,q1=0,fuera=0;
 for(int n=n0;n<=n1;n++){vector<u>P(n+1,1);for(int i=1;i<=n;i++)P[i]=P[i-1]*3;u N=P[n];vector<u>Z(N),U(N);
  for(u s=0;s<N;s++){u t=s,z=0,o=0;for(int i=0;i<n;i++,t/=3){if(t%3==0)z|=1u<<i;else if(t%3==1)o|=1u<<i;}Z[s]=z;U[s]=o;}
  vector<B>D(N),L(N),V(N),K(N);
  for(int w=3;w<=n;w++)for(int k=1;k<=w;k+=w-1){int m=w-k+1;u F=(1u<<w)-1;
   // orden: s con mas lecturas depende de menos lecturas; quitar p = sumar (2-digito)*P[p] > s, asi que D se rellena de mayor a menor s
   for(u s=N;s-->0;){int r=__builtin_popcount(Z[s]|U[s]);bool d=true;for(int a=0;a+w<=n&&d;a++)d=__builtin_popcount(U[s]&(F<<a))>=k||__builtin_popcount(Z[s]&(F<<a))>=m;
    K[s]=d;int b=d?r:99;u t=s;for(int i=0;i<n;i++,t/=3){int g=t%3;if(g<2)b=min(b,(int)D[s+(2-g)*P[i]]);}D[s]=b;}
   // L = menor C entre las cadenas compatibles; V = peor exceso con el mejor algoritmo; leer p = restar, asi que de menor a mayor s
   for(u s=0;s<N;s++){int r=__builtin_popcount(Z[s]|U[s]);if(r==n){L[s]=D[s];V[s]=n-L[s];if(!K[s])abort();continue;}int l=99,b=99;u t=s;bool pr=true;
    for(int i=0;i<n;i++,t/=3)if(t%3==2){u a=s-2*P[i],o=s-P[i];if(pr){l=min(L[a],L[o]);pr=false;}b=min(b,(int)max(V[a],V[o]));}
    L[s]=l;V[s]=K[s]?r-l:b;}
   int R=V[N-1],G=0;for(u x=0;x<(1u<<n);x++){u q=0;for(int a=0;a+w<=n;a++)for(int i=a+w-1;__builtin_popcount(q&x&(F<<a))<k&&__builtin_popcount(q&~x&(F<<a))<m;i--)q|=1u<<i;
    u s=0;for(int i=0;i<n;i++)s+=(x>>i&1)*P[i];G=max(G,__builtin_popcount(q)-(int)D[s]);}
   int d=max(k,m)-1,q=(n-w)/(w+1),r=(n-w)%(w+1),f=d*(1+q)+min(d,max(0,r-2));casos++;q1+=q>=1;fuera+=r>=3&&r<=d+1;
   if(R!=f){mR++;printf("R distinto n%d w%d k%d R%d f%d\n",n,w,k,R,f);}if(G!=f){mG++;printf("G distinto n%d w%d k%d G%d f%d\n",n,w,k,G,f);}}}
 printf("n %d-%d: %ld casos (%ld con dos bloques o mas, %ld con el tramo dificil del Paso 7); fallos del mejor algoritmo %ld, fallos de la regla %ld\n",n0,n1,casos,q1,fuera,mR,mG);}
