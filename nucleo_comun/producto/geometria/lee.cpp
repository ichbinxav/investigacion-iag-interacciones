#include <cstdio>
#include <iostream>
#include <vector>
#include <queue>
#include <numeric>
#include <string>
#include <algorithm>
using namespace std; const int N=210; int a,k,m,w,R1; vector<int> x,u,z,leido,vivas; long lect;
bool dec(int e){return u[e]>=k||z[e]>=m;}
#define VENT(v) for(int i=max(0,(v)/N-a+1);i<=min((v)/N,N-a);i++)for(int j=max(0,(v)%N-a+1);j<=min((v)%N,N-a);j++)
priority_queue<pair<int,int>>*pq=nullptr;
void ini(){u.assign(N*N,0);z=u;leido=u;vivas=u;lect=0;for(int v=0;v<N*N;v++){int c=0;VENT(v)c++;vivas[v]=c;}}
void lee(int v){leido[v]=1;lect++;VENT(v){int e=i*N+j;if(dec(e))continue;(x[v]?u:z)[e]++;if(dec(e))for(int p=0;p<a;p++)for(int q=0;q<a;q++)vivas[e+p*N+q]--;}}
int main(){string nom,s;while(cin>>nom>>s){x.assign(N*N,0);for(int i=0;i<N*N;i++)x[i]=s[i]-'0';
 int cs[4][2]={{3,2},{5,13},{5,5},{7,25}};
 for(auto&c:cs){a=c[0];k=c[1];w=a*a;m=w-k+1;long res[5];long viol=0,cotaC=0;
  // cota teorica por celda
  vector<int> lim(N*N,0);for(int i=0;i+a<=N;i++)for(int j=0;j+a<=N;j++){int o=0;for(int p=0;p<a;p++)for(int q=0;q<a;q++)o+=x[(i+p)*N+j+q];int t=o>=k?k+w-o:m+o;for(int p=0;p<a;p++)for(int q=0;q<a;q++){int&l=lim[(i+p)*N+j+q];l=max(l,t);}}
  for(int modo=0;modo<2;modo++){ini();vector<int> ord(w);if(!modo)for(int i=0;i<w;i++)ord[i]=i;else{int g=max(2,(int)(w*0.618));while(gcd(g,w)>1)g++;for(int i=0;i<w;i++)ord[i]=(i*g)%w;}
   vector<int> pos(w);for(int i=0;i<w;i++)pos[ord[i]]=i+1;
   for(int t=0;t<w;t++)for(int v=0;v<N*N;v++)if((v/N+a*(v%N))%w==ord[t]&&vivas[v]>0){lee(v);if(t+1>lim[v])viol++;}
   res[modo]=lect;if(!modo){for(int v=0;v<N*N;v++)cotaC+=pos[(v/N+a*(v%N))%w]<=lim[v];}}
  // regla de la derecha por filas: ventana a ventana, lee desde la esquina inferior derecha
  ini();for(int i=0;i+a<=N;i++)for(int j=0;j+a<=N;j++){int e=i*N+j;for(int p=a-1;p>=0&&!dec(e);p--)for(int q=a-1;q>=0&&!dec(e);q--)if(!leido[e+p*N+q])lee(e+p*N+q);}res[2]=lect;
  // voraz: celda en mas ventanas sin decidir (cola perezosa; vivas solo baja)
  ini();{priority_queue<pair<int,int>>Q;for(int v=0;v<N*N;v++)Q.push({vivas[v],-v});while(!Q.empty()){auto t=Q.top();Q.pop();int v=-t.second;if(vivas[v]==0)continue;if(vivas[v]<t.first){Q.push({vivas[v],-v});continue;}lee(v);}}res[3]=lect;
  // certificado de minimalidad para esta entrada: mejor familia de ventanas disjuntas
  long inf=0;for(int oi=0;oi<a;oi++)for(int oj=0;oj<a;oj++){long t=0;for(int i=oi;i+a<=N;i+=a)for(int j=oj;j+a<=N;j+=a){int o=0;for(int p=0;p<a;p++)for(int q=0;q<a;q++)o+=x[(i+p)*N+j+q];t+=o>=k?k:m;}inf=max(inf,t);}
  double T=N*N;printf("%s a=%d k=%d color=%.4f disperso=%.4f derecha=%.4f voraz=%.4f inferior_x=%.4f inferior_siempre=%.4f cota_color=%.4f violaciones=%ld\n",nom.c_str(),a,k,res[0]/T,res[1]/T,res[2]/T,res[3]/T,inf/T,min(k,m)*double((N/a)*(N/a))/T,cotaC/T,viol);fflush(stdout);}}}
