/* Busca Y (16 valores 0..127) que separe todas las reglas de cada clase. Entrada por linea de red: id nclases, y por clase: n y n veces (op i j d); op 0 copia 1 min 2 max 3 hueco.
   Salida: id choques pasos y0..y15.  segundo semilla segundos_por_red */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static int C,n[16],R[16][64][4];static int sat(int v){return v<0?0:v>127?127:v;}
static int pega(int*Y){int t=0;for(int c=0;c<C;c++){unsigned char s[128]={0};for(int k=0;k<n[c];k++){int*r=R[c][k],a=Y[r[1]],b=r[0]?Y[r[2]]:0,v=r[0]==0?a:r[0]==1?(a<b?a:b):r[0]==2?(a>b?a:b):abs(a-b);v=sat(v+r[3]);t+=s[v];s[v]=1;}}return t;}
int main(int ac,char**av){srandom(atoi(av[1]));long max=atol(av[2]);int id;
 while(scanf("%d %d",&id,&C)==2){for(int c=0;c<C;c++){scanf("%d",&n[c]);if(n[c]>64)return 2;for(int k=0;k<n[c];k++)for(int q=0;q<4;q++)scanf("%d",&R[c][k][q]);}
  int B[16],bc=9999;long p=0;
  while(p<max&&bc){int g[15],Y[16];for(int i=0;i<15;i++)g[i]=i+1;for(int i=14;i>0;i--){int j=random()%(i+1),t=g[i];g[i]=g[j];g[j]=t;}
   Y[15]=random()%7;for(int i=14;i>=0;i--)Y[i]=Y[i+1]+g[i];int c=pega(Y);double T=1.5;
   for(int q=0;q<30000&&c;q++,p++){int Z[16];memcpy(Z,Y,sizeof Y);int k=random()%16,m=random()%10;
    if(m<4)Z[k]=sat(Z[k]+(int)(random()%7)-3);else if(m<7){int s=(int)(random()%5)-2;for(int i=0;i<=k;i++)Z[i]=sat(Z[i]+s);}else if(m<9)Z[k]=random()%128;else{int j=random()%16;Z[k]=Y[j];Z[j]=Y[k];}
    int e=pega(Z);if(e<=c||random()/2147483647.<exp((c-e)/T)){memcpy(Y,Z,sizeof Y);c=e;}T=T*.9997;if(T<.12)T=.12;if(c<bc){bc=c;memcpy(B,Y,sizeof Y);}}
   if(c<bc){bc=c;memcpy(B,Y,sizeof Y);}}
  printf("%d %d %ld",id,bc,p);for(int i=0;i<16;i++)printf(" %d",B[i]);printf("\n");fflush(stdout);}}
