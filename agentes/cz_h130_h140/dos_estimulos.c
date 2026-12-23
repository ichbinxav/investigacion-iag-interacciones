/* Recocido incremental: dos estimulos x creciente, y decreciente que separen las 2632 reglas de H140.
   (Orden opuesto obligatorio: si x_i<=x_j e y_i<=y_j, min(i,j) y copia i responden igual en ambos.)
   uso: dos_estimulos semilla segundos */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <stdint.h>
static uint64_t s;static inline uint64_t rn(){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
static double ru(){return (rn()>>11)*(1.0/9007199254740992.0);}
static short C[16384];static int col;
static inline int cl(int v){return v<0?0:v>127?127:v;}
static inline void seg(int u,int w,int g){for(int d=-3;d<=3;d++){short*p=&C[cl(u+d)*128+cl(w+d)];if(g>0){if(*p>0)col++;(*p)++;}else{(*p)--;if(*p>0)col--;}}}
static void node(int*x,int*y,int k,int g){seg(x[k],y[k],g);for(int o=0;o<16;o++)if(o!=k){int i=o<k?o:k,j=o<k?k:o;seg(x[i],y[j],g);seg(x[j],y[i],g);seg(x[j]-x[i],y[i]-y[j],g);}}
static void rnd(int*v,int dir){int m[128]={0},c=0;while(c<16){int k=rn()%128;if(!m[k]){m[k]=1;c++;}}int p=0;for(int i=0;i<128;i++)if(m[i])v[dir?15-p++:p++]=i;}
int main(int c_,char**a){s=88172645463325252ULL^(atoll(a[1])*0x9E3779B97F4A7C15ULL);for(int i=0;i<20;i++)rn();
 time_t t0=time(0);int lim=atoi(a[2]),best=9999;long tot=0;int stop=0;
 while(!stop){int v[2][16];rnd(v[0],0);rnd(v[1],1);for(int i=0;i<16384;i++)C[i]=0;col=0;
  for(int i=0;i<16;i++){seg(v[0][i],v[1][i],1);for(int j=i+1;j<16;j++){seg(v[0][i],v[1][j],1);seg(v[0][j],v[1][i],1);seg(v[0][j]-v[0][i],v[1][i]-v[1][j],1);}}
  long IT=6000000;double T=3;
  for(long it=0;it<IT;it++){tot++;if((it&1023)==0){T=3.0*pow(0.15/3.0,(double)it/IT);if(time(0)-t0>=lim){stop=1;break;}}
   int q=rn()&1,k=rn()%16,o=v[q][k],z=(ru()<.8)?o+(int)(rn()%9)-4:(int)(rn()%128);
   int lo,hi;if(!q){lo=k?v[0][k-1]+1:0;hi=k<15?v[0][k+1]-1:127;}else{lo=k<15?v[1][k+1]+1:0;hi=k?v[1][k-1]-1:127;}
   if(z<lo||z>hi||z==o)continue;int c=col;node(v[0],v[1],k,-1);v[q][k]=z;node(v[0],v[1],k,1);
   if(col<=c||ru()<exp((c-col)/T)){if(col<best){best=col;if(best<9){printf("%ld s, %ld eval, choques %d x",(long)(time(0)-t0),tot,best);for(int i=0;i<16;i++)printf(" %d",v[0][i]);printf(" y");for(int i=0;i<16;i++)printf(" %d",v[1][i]);puts("");fflush(stdout);}if(!best)return 0;}}
   else{node(v[0],v[1],k,-1);v[q][k]=o;node(v[0],v[1],k,1);}}}
 printf("fin %ld eval mejor %d\n",tot,best);}
