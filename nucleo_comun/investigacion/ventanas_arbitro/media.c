// Arbitro: optimo exacto de la media (bits iid) frente a la regla de la derecha, 3^n estados; programa propio.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
int main(int c,char**v){int N0=atoi(v[1]),N1=atoi(v[2]);double T=atof(v[3]);double ps[]={.02,.1,.2,.35,.5,.65,.8,.9,.98};int np=9,tot=0,mal=0;double md=0;
for(int n=N0;n<=N1;n++){int P[20];P[0]=1;for(int i=0;i<n;i++)P[i+1]=3*P[i];int S=P[n];double*V=malloc(S*sizeof(double)),*R=malloc(S*sizeof(double));signed char*D=malloc(S);
 for(int w=2;w<=n;w++)for(int k=1;k<=w-k+1;k++){int m=w-k+1;
  for(int s=0;s<S;s++){int a[20],t=s;for(int i=0;i<n;i++){a[i]=t%3;t/=3;}int f=-1;
   for(int b=0;b+w<=n&&f<0;b++){int u=0,z=0;for(int i=b;i<b+w;i++){u+=a[i]==1;z+=a[i]==0;}if(u<k&&z<m)f=b;}
   if(f<0)D[s]=-1;else{int i=f+w-1;while(a[i]!=2)i--;D[s]=i;}}
  for(int j=0;j<np;j++){if((double)clock()/CLOCKS_PER_SEC>T){printf("corte n=%d w=%d k=%d\n",n,w,k);goto fin;}double p=ps[j],q=1-p;
   for(int s=0;s<S;s++){if(D[s]<0){V[s]=R[s]=0;continue;}double b=1e9;for(int i=0;i<n;i++)if(s/P[i]%3==2){double x=p*V[s-P[i]]+q*V[s-2*P[i]];if(x<b)b=x;}V[s]=1+b;int i=D[s];R[s]=1+p*R[s-P[i]]+q*R[s-2*P[i]];}
   double d=R[S-1]-V[S-1];tot++;if(d>md)md=d;if(d>1e-9){mal++;if(mal<25)printf("PEOR n=%d w=%d k=%d p=%.2f opt %.9f regla %.9f dif %.3e\n",n,w,k,p,V[S-1],R[S-1],d);}}}
 printf("hasta n=%d casos=%d regla no optima=%d max dif=%.3e\n",n,tot,mal,md);fflush(stdout);}
fin:printf("FIN casos=%d malas=%d maxdif=%.3e\n",tot,mal,md);}
