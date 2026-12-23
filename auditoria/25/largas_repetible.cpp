// Copia de revision_ventanas/largas.cpp (auditoria 25): el primer argumento es el numero de rondas, no segundos; asi se repite igual.
// Cadenas largas. C se calcula por caminos (restricciones de diferencias, Bellman-Ford), no con el certificado voraz de la demostracion.
// Busca superar la formula subiendo la cuesta (cambia bits y se queda lo que no empeora), empezando al azar y desde la cadena extrema del Paso 4.
// Ademas juega el adversario de la segunda parte, escrito desde el texto, contra lectores al azar, golosos y la propia regla.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <random>
#include <algorithm>
using namespace std; typedef vector<char> S; mt19937 R(20261223);
int F(int n,int w,int k){int d=max(k,w-k+1)-1,q=(n-w)/(w+1),r=(n-w)%(w+1);return d*(1+q)+min(d,max(0,r-2));}
int menor(const S&x,int w,int k,int b){int n=x.size(),nec=b?k:w-k+1;vector<int>P(n+1,0),un(n+1,0);for(int i=0;i<n;i++)un[i+1]=un[i]+(x[i]==b);
 for(bool c=true;c;){c=false;for(int i=1;i<=n;i++){int v=P[i-1];if(i>=w&&un[i]-un[i-w]>=nec)v=max(v,P[i-w]+nec);if(v>P[i]){P[i]=v;c=true;}}
  for(int i=n;i>=1;i--){int v=P[i]-(x[i-1]==b);if(v>P[i-1]){P[i-1]=v;c=true;}}}return P[n]-P[0];}
int exceso(const S&x,int w,int k){int n=x.size(),m=w-k+1,Q=0;S q(n,0);for(int s=0;s+w<=n;s++){int u=0,z=0;for(int i=s;i<s+w;i++)if(q[i])x[i]?u++:z++;for(int i=s+w-1;u<k&&z<m;i--)if(!q[i]){q[i]=1;Q++;x[i]?u++:z++;}}
 return Q-menor(x,w,k,1)-menor(x,w,k,0);}
S extrema(int w,int k,int n){int d=w-k,c=n/(w+1),p=n%(w+1);S x;if(p<1||p>d+1||!c)return x;x.push_back(1);x.insert(x.end(),p-1,0);while(c--){x.insert(x.end(),k-1,1);x.insert(x.end(),d-p+1,0);x.insert(x.end(),2,1);x.insert(x.end(),p-1,0);}return x;}
long jug=0,malj=0;
void juega(int n,int w,int k,int modo){int d=w-k,q=(n-w)/(w+1),r=(n-w)%(w+1),t=r-2;bool art=t>=1&&t<=d-1;int nb=art?q:r<=2?q+1:q+2,g=q*(w+1);
 vector<int>T(n,0);for(int j=0;j<nb;j++)for(int i=0;i<=d;i++)T[j*(w+1)+i]=1;if(art)for(int i=0;i<=t;i++){T[g+i]=2;T[g+w+1+i]=4;if(i<d-t)T[g+t+2+i]=3;}
 if(art)for(int i=t+1;i<d-t;i++)T[g+t+2+i]=3;
 S a(n,2);int Q=0,C0=0;auto cu=[&](int s,int b){int c=0;for(int i=s;i<s+w;i++)c+=a[i]==b;return c;};
 auto zona=[&](int m1,int m2,int b){int c=0;for(int i=0;i<n;i++)if((T[i]==m1||T[i]==m2)&&a[i]==b)c++;return c;};
 for(;;){vector<int>pend;for(int s=0;s+w<=n;s++){int z=cu(s,0);if(z>d)malj++;if(cu(s,1)<k&&z<=d)pend.push_back(s);}if(pend.empty())break;
  int p;if(modo==0){do p=R()%n;while(a[p]!=2);}else if(modo==1){int s=pend[0];p=s+w-1;while(a[p]!=2)p--;}else if(modo==2){vector<int>v(n,0);for(int s:pend)for(int i=s;i<s+w;i++)if(a[i]==2)v[i]++;int M=*max_element(v.begin(),v.end());vector<int>o;for(int i=0;i<n;i++)if(v[i]==M)o.push_back(i);p=o[R()%o.size()];}
  else {int s=pend[R()%pend.size()];do p=s+R()%w;while(a[p]!=2);}   // elige una ventana sin decidir y lee en ella
  int b=1;if(T[p]==1){b=0;for(int s=max(0,p-w+1);s<=p&&s+w<=n;s++)if(cu(s,0)>=d)b=1;}
  else if(T[p]>1){bool ra=zona(2,3,1),rd=zona(4,3,1);if(ra&&rd)b=1;else if(!ra&&!rd)b=T[p]==3?0:zona(T[p],T[p],0)<t?0:1;else b=ra?(T[p]==2?1:zona(4,3,0)<d?0:1):(T[p]==4?1:zona(2,3,0)<d?0:1);}
  a[p]=b;Q++;C0+=!b;}
 S x=a;for(auto&c:x)if(c==2)c=1;jug++;if(Q-menor(x,w,k,1)-menor(x,w,k,0)<F(n,w,k)){if(malj++<3)printf("ADVERSARIO corto n%d w%d k%d\n",n,w,k);}}
int main(int c,char**v){int seg=atoi(v[1]);R.seed(atoi(v[2]));long cad=0,pasa=0,ig=0,ext=0,maln=0;
 while(seg-->0){int w=3+R()%16,k=2+R()%(w-2),n=w+R()%(4*w+6),f=F(n,w,k);bool g=k>w-k+1;int a=g?w-k+1:k;
  S e=extrema(w,a,n);if(e.size()){if((int)e.size()!=n)abort();if(g)for(auto&b:e)b=!b;ext++;if(exceso(e,w,k)!=f){maln++;printf("EXTREMA n%d w%d k%d\n",n,w,k);}}
  S x(n);if(e.size()&&R()%2){x=e;for(int i=0;i<3;i++)x[R()%n]^=1;}else for(auto&b:x)b=R()%w<(unsigned)k;int m=exceso(x,w,k);
  for(int i=0;i<400;i++){S y=x;int h=1+R()%3;while(h--)y[R()%n]^=1;int z=exceso(y,w,k);cad++;if(z>f){if(pasa++<3)printf("SUPERA n%d w%d k%d %d>%d\n",n,w,k,z,f);}if(z>=m){m=z;x=y;}}
  ig+=m==f;for(int i=0;i<8;i++)juega(n,w,a,i%4);}
 printf("cadenas %ld (busquedas que llegan justo a la formula %ld), la superan %ld | extremas %ld, no la alcanzan %ld | partidas contra el adversario %ld, fallos %ld\n",cad,ig,pasa,ext,maln,jug,malj);}
