// Arbitro: juego exacto con costes extremos. Conjetura V<=B (d mas caros por tramo de w+1, mejor desplazamiento) y cociente precios/V.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
int n,w,k,m,P[12],S,c[12];int *f,*g,*V;char*D;
int cmp(const void*a,const void*b){return *(int*)b-*(int*)a;}
int main(int ac,char**av){double T=atof(av[1]);srand(5);int tot=0,mc=0,mprint=0;double mr=0;int pal[5][4]={{1,50,1,50},{1,10,100,1000},{1,1,1,60},{1,2,4,8},{1,60,60,60}};
while((double)clock()/CLOCKS_PER_SEC<T){static int bc[12],bn;static double br;int cfg=(int)((double)clock()/CLOCKS_PER_SEC/T*6);if(cfg>5)cfg=5;n=4+cfg;w=3;k=2;m=2;int d=1;
 if(bn!=n){if(bn)printf("ESCALADA n=%d mejor precios/V=%.3f c=",bn,br);for(int i=0;i<bn;i++)printf("%d ",bc[i]);if(bn)puts("");for(int i=bn;i<n;i++)bc[i]=1;if(!bn)for(int i=0;i<n;i++)bc[i]=1+rand()%8;bn=n;br=0;fflush(stdout);}
 for(int i=0;i<n;i++)c[i]=bc[i];int h=rand()%4;for(int j=0;j<h;j++)c[rand()%n]=1+rand()%(rand()%3?12:60);
 P[0]=1;for(int i=0;i<n;i++)P[i+1]=3*P[i];S=P[n];f=malloc(4*S);g=malloc(4*S);V=malloc(4*S);D=malloc(S);
 for(int s=0;s<S;s++){int a[12],t=s,l=0;for(int i=0;i<n;i++){a[i]=t%3;t/=3;if(a[i]<2)l+=c[i];}int ok=1;for(int b=0;b+w<=n&&ok;b++){int u=0,z=0;for(int i=b;i<b+w;i++){u+=a[i]==1;z+=a[i]==0;}ok=u>=k||z>=m;}D[s]=ok;f[s]=ok?l:1<<28;}
 for(int s=S-1;s>=0;s--)for(int i=0;i<n;i++){int a=s/P[i]%3;if(a<2){int t=s+(2-a)*P[i];if(f[t]<f[s])f[s]=f[t];}}
 for(int s=0;s<S;s++){int l=0,j=-1;for(int i=0;i<n;i++)if(s/P[i]%3<2)l+=c[i];else j=i;if(j<0)g[s]=f[s];else{int x=g[s-P[j]],y=g[s-2*P[j]];g[s]=x<y?x:y;}
  if(D[s])V[s]=l-g[s];else{int b=1<<28;for(int i=0;i<n;i++)if(s/P[i]%3==2){int x=V[s-P[i]],y=V[s-2*P[i]];if(y>x)x=y;if(x<b)b=x;}V[s]=b;}}
 int B=1<<28;for(int o=0;o<=w;o++){int t=0,a=0;while(a<n){int e=a==0&&o?o:a+w+1;if(e>n)e=n;int z[12],h=0;for(int i=a;i<e;i++)z[h++]=c[i];qsort(z,h,4,cmp);for(int i=0;i<h&&i<d;i++)t+=z[i];a=e;}if(t<B)B=t;}
 int G=0;for(int x=0;x<1<<n;x++){int r[12],R[12],L=0,full=0;for(int i=0;i<n;i++){r[i]=c[i];R[i]=2;full+=(x>>i&1)*P[i];}
  for(int b=0;b+w<=n;b++)for(;;){int u=0,z=0;for(int i=b;i<b+w;i++){u+=R[i]==1;z+=R[i]==0;}if(u>=k||z>=m)break;int M=k-u>m-z?k-u:m-z,id[12],h=0;for(int i=b;i<b+w;i++)if(R[i]==2)id[h++]=i;
   for(int i=1;i<h;i++)for(int j=i;j&&r[id[j]]<r[id[j-1]];j--){int t=id[j];id[j]=id[j-1];id[j-1]=t;}int e=r[id[0]];for(int i=0;i<M;i++)r[id[i]]-=e;R[id[0]]=x>>id[0]&1;L+=c[id[0]];}
  if(L-f[full]>G)G=L-f[full];}
 int v=V[S-1];if((double)G/v>=br){br=(double)G/v;for(int i=0;i<n;i++)bc[i]=c[i];}tot++;if(v>B){mc++;if(mprint++<12){printf("CONTRA n=%d w=%d k=%d V=%d B=%d c=",n,w,k,v,B);for(int i=0;i<n;i++)printf("%d ",c[i]);puts("");}}
 if((double)G/v>mr){mr=(double)G/v;printf("precios/V=%.3f n=%d w=%d k=%d V=%d pre=%d c=",mr,n,w,k,v,G);for(int i=0;i<n;i++)printf("%d ",c[i]);puts("");fflush(stdout);}
 free(f);free(g);free(V);free(D);}
printf("(ultimo n sin linea ESCALADA: ver maximo)\n");printf("FIN juegos=%d contraejemplos conjetura=%d max precios/V=%.3f\n",tot,mc,mr);}
