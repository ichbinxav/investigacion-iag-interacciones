// Comprobacion independiente: fuerza bruta de la regla, del certificado minimo y del juego optimo.
// No usa el certificado voraz ni la demostracion. Estado ternario: digito 0,1 = leido, 2 = sin leer.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef signed char B;
int main(int c,char**v){int N0=atoi(v[1]),N1=atoi(v[2]);int tot=0,mal=0,viejo=0;
for(int n=N0;n<=N1;n++){int P[20];P[0]=1;for(int i=0;i<n;i++)P[i+1]=P[i]*3;int S=P[n];
 B*D=malloc(S),*f=malloc(S),*g=malloc(S),*V=malloc(S);
 for(int w=1;w<=n;w++)for(int k=1;k<=w;k++){ int borde=(k==1||k==w); if(!borde&&k!=2)continue; // k=2: control
  int m=w-k+1,d=(k>m?k:m)-1;
  // f: menos lecturas de un subestado decidido
  for(int s=0;s<S;s++){int a[20],l=0,t=s;for(int i=0;i<n;i++){a[i]=t%3;t/=3;l+=a[i]<2;}
   int ok=1;for(int b=0;b+w<=n&&ok;b++){int u=0,z=0;for(int i=b;i<b+w;i++){u+=a[i]==1;z+=a[i]==0;}ok=u>=k||z>=m;}
   D[s]=ok;f[s]=ok?l:100;}
  // en base 3 el 2 es el mayor: los subestados tienen indice mayor, se recorre hacia abajo
  for(int s=S-1;s>=0;s--)for(int i=0;i<n;i++){int a=s/P[i]%3;if(a<2){int q=s+(2-a)*P[i];if(f[q]<f[s])f[s]=f[q];}}
  // g: certificado minimo entre las cadenas compatibles; V: valor del juego
  int Q;for(int s=0;s<S;s++){int l=0,j=-1;for(int i=0;i<n;i++){if(s/P[i]%3<2)l++;else j=i;}
   if(j<0)g[s]=f[s];else{B x=g[s-P[j]],y=g[s-2*P[j]];g[s]=x<y?x:y;}
   if(D[s])V[s]=l-g[s];else{int best=100;for(int i=0;i<n;i++)if(s/P[i]%3==2){int x=V[s-P[i]],y=V[s-2*P[i]];if(y>x)x=y;if(x<best)best=x;}V[s]=best;}}
  // regla de la derecha
  int G=0;for(int x=0;x<(1<<n);x++){int s=S-1,L=0,full=0;for(int i=0;i<n;i++)full+=((x>>i)&1)*P[i];
   for(int b=0;b+w<=n;b++){int u=0,z=0;for(int i=b;i<b+w;i++){int a=s/P[i]%3;u+=a==1;z+=a==0;}
    for(int i=b+w-1;u<k&&z<m;i--)if(s/P[i]%3==2){int y=(x>>i)&1;s-=(2-y)*P[i];L++;u+=y;z+=!y;}}
   if(L-f[full]>G)G=L-f[full];}
  int q=(n-w)/(w+1),r=(n-w)%(w+1);int e=r-2>0?r-2:0;if(e>d)e=d;int F0=d*(1+q)+e,F=borde?(w-1)*((n+1)/(w+1)):F0;
  int R=V[S-1];tot++;if(G!=F||R!=F){mal++;printf("FALLO ");}if(borde&&F0!=F)viejo++;
  printf("n=%d w=%d k=%d regla=%d optimo=%d nueva=%d vieja=%d\n",n,w,k,G,R,F,F0);fflush(stdout);}
 free(D);free(f);free(g);free(V);}
printf("casos=%d fallos=%d; en bordes la vieja difiere en %d\n",tot,mal,viejo);}
