// Desigualdad de intercambio en familias generales: conjuntos S_g (2..4) con umbral k_g; u=bit0, r=bit1; todo S con u contiene r. Bits 2..n-1 libres. bits iid p.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){int n=atoi(v[1]);long T=atol(v[2]);srand(77);int P[12];P[0]=1;for(int i=0;i<n;i++)P[i+1]=3*P[i];int S=P[n];double*V=malloc(S*8);
long mal[3]={0},tot=0;double peor[3]={0};int impr=0;
for(long t=0;t<T;t++){int G=2+rand()%6,set[8],k[8],m[8];double p=(1+rand()%9)/10.,q=1-p;int modo=rand()%3; // 0 umbral general, 1: solo k_g=1 (OR), 2: mismos tamanos/umbral
 for(int g=0;g<G;g++){set[g]=rand()%(1<<n);if(g==0)set[g]|=3;if(set[g]&1)set[g]|=2;if(g==1)set[g]=(set[g]&~1)|2;int z=__builtin_popcount(set[g]);if(z<1){set[g]=2;z=1;}
  k[g]=modo==1?1:1+rand()%z;m[g]=z-k[g]+1;}
 if(modo==2){int z=__builtin_popcount(set[0]),ok=1;for(int g=1;g<G;g++)if(__builtin_popcount(set[g])!=z)ok=0;if(!ok)continue;for(int g=1;g<G;g++)k[g]=k[0],m[g]=m[0];}
 for(int s=0;s<S;s++){int a[12],x=s,o=0,z=0;for(int i=0;i<n;i++){a[i]=x%3;x/=3;if(a[i]==1)o|=1<<i;if(a[i]==0)z|=1<<i;}int un=0;
  for(int g=0;g<G;g++)if(__builtin_popcount(o&set[g])<k[g]&&__builtin_popcount(z&set[g])<m[g])un=1;
  if(!un){V[s]=0;continue;}double b=1e9;for(int i=0;i<n;i++)if(a[i]==2){double y=1+p*V[s-P[i]]+q*V[s-2*P[i]];if(y<b)b=y;}V[s]=b;}
 int f=S-1-8; // u,r=0; suma digitos: u*1+r*3
 #define W(u,r) V[f+(u)+3*(r)]
 double d1=W(1,2)+q*W(0,1)-W(2,1)-q*W(1,0),d0=W(0,2)+p*W(1,0)-W(2,0)-p*W(0,1);double d=d1<d0?d1:d0;tot++;
 if(d<-1e-9){mal[modo]++;if(d<peor[modo])peor[modo]=d;if(impr<6||(modo==1&&mal[1]<3)){impr++;printf("modo%d p%.1f d1 %.4f d0 %.4f ",modo,p,d1,d0);for(int g=0;g<G;g++)printf("[%x k%d m%d] ",set[g],k[g],m[g]);puts("");}}}
printf("total %ld fallos general %ld (%.4f) OR %ld (%.4f) iguales %ld (%.4f)\n",tot,mal[0],peor[0],mal[1],peor[1],mal[2],peor[2]);}
