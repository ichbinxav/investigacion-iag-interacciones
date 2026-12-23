// En TODOS los estados (3^n): (i) la lectura de la regla de la derecha es optima para la media; (ii) desigualdad de intercambio
// V(u=v,r?)+P(1-v)V(r=v,u=1-v) >= V(r=v,u?)+P(1-v)V(u=v,r=1-v), para u<r tales que toda ventana sin decidir (en el estado con u,r ocultos) que contiene u contiene r.
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){int N=atoi(v[1]);double ps[]={.1,.35,.5,.8};long est=0,mal=0,ine=0,mali=0;double peor=0;
for(int n=2;n<=N;n++){int P[20];P[0]=1;for(int i=0;i<n;i++)P[i+1]=3*P[i];int S=P[n];double*V=malloc(S*8);
for(int w=2;w<=n;w++)for(int k=1;k<=w-k+1;k++)for(int j=0;j<4;j++){int m=w-k+1;double p=ps[j],q=1-p;
 for(int s=0;s<S;s++){int a[20],t=s;for(int i=0;i<n;i++){a[i]=t%3;t/=3;}int f=-1;
  for(int b=0;b+w<=n&&f<0;b++){int u=0,z=0;for(int i=b;i<b+w;i++){u+=a[i]==1;z+=a[i]==0;}if(u<k&&z<m)f=b;}
  if(f<0){V[s]=0;continue;}
  double b=1e9,rv=0;int r=f+w-1;while(a[r]!=2)r--;
  for(int i=0;i<n;i++)if(a[i]==2){double x=1+p*V[s-P[i]]+q*V[s-2*P[i]];if(x<b)b=x;if(i==r)rv=x;}
  V[s]=b;est++;if(rv>b+1e-9){mal++;if(mal<6){printf("NO OPT n%d w%d k%d p%.2f ",n,w,k,p);for(int i=0;i<n;i++)printf("%d",a[i]);printf(" r=%d dif %.4g\n",r,rv-b);}}
  // intercambio: pares u<r ocultos; ventanas anteriores sin importar -> exigir anidamiento
  for(int u=0;u<n;u++)if(a[u]==2)for(int R=u+1;R<n&&R<u+w;R++)if(a[R]==2){
   // anidamiento: ninguna ventana que contenga u y no R queda sin decidir con u oculto y R oculto
   int ok=1;for(int g=0;g+w<=n;g++)if(g<=u&&u<g+w&&R>=g+w){int o=0,z=0;for(int i=g;i<g+w;i++){o+=a[i]==1;z+=a[i]==0;}if(o<k&&z<m)ok=0;}
   if(!ok)continue;
   for(int val=0;val<2;val++){double pv=val?q:p;int su=s-(2-val)*P[u],sr=s-(2-val)*P[R];
    double d=V[su]+pv*V[sr-(2-(1-val))*P[u]]-V[sr]-pv*V[su-(2-(1-val))*P[R]];ine++;
    if(d<-1e-9){mali++;if(d<peor)peor=d;if(mali<6){printf("DESIG n%d w%d k%d p%.2f v%d u%d r%d ",n,w,k,p,val,u,R);for(int i=0;i<n;i++)printf("%d",a[i]);printf(" d=%.4g\n",d);}}}}
 }}
printf("n<=%d estados=%ld regla no optima=%ld | desigualdades=%ld fallos=%ld peor=%.4g\n",n,est,mal,ine,mali,peor);fflush(stdout);free(V);}}
