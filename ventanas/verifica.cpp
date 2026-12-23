// Comprueba en cadenas largas: Lema 1 (T leido y ganadores conocidos elegidos), Lema 2, cota superior, y la cadena extrema del Paso 4.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <random>
#include <algorithm>
using namespace std; typedef vector<char> V; long lem1=0,lem2=0,cota=0,ext=0,ncad=0,next_=0;
int f(int n,int w,int k){int d=max(k,w-k+1)-1,q=(n-w)/(w+1),r=(n-w)%(w+1);return d*(1+q)+min(d,max(0,r-2));}
int corre(const V&x,int w,int k){int n=x.size(),m=w-k+1,d=max(k,m)-1;V q(n,0),T(n,0);int Q=0,C=0;
 for(int s=0;s+w<=n;s++){int u=0,z=0,un=0;for(int i=s;i<s+w;i++){un+=x[i];if(q[i]){if(x[i])u++;else z++;}}
  for(int i=s+w-1;u<k&&z<m;i--)if(!q[i]){q[i]=1;Q++;if(x[i])u++;else z++;}
  int g=un>=k,nec=g?k:m,h=0;for(int i=s;i<s+w;i++)h+=T[i]&&x[i]==g;
  for(int i=s+w-1;h<nec;i--)if(!T[i]&&x[i]==g){T[i]=1;C++;h++;}
  for(int i=s;i<s+w;i++){if(T[i]&&!q[i])lem1++;if(q[i]&&x[i]==g&&!T[i])lem1++;}}
 int a=0;for(int i=0;i<n;i++){a+=q[i]&&!T[i];if(i>w)a-=q[i-w-1]&&!T[i-w-1];if(i>=w&&a>d)lem2++;}
 if(Q-C>f(n,w,k))cota++;ncad++;return Q-C;}
int main(int c,char**v){int w0=atoi(v[1]),w1=atoi(v[2]),rep=atoi(v[3]);mt19937 R(7+w0);
 for(int w=w0;w<=w1;w++)for(int k=2;k<w;k++){int m=w-k+1,a=min(k,m),d=w-a;
  for(int cc=1;cc<=4;cc++)for(int rho=1;rho<=d+1;rho++){V x;x.push_back(1);x.insert(x.end(),rho-1,0);for(int j=0;j<cc;j++){x.insert(x.end(),a-1,1);x.insert(x.end(),d-rho+1,0);x.insert(x.end(),2,1);x.insert(x.end(),rho-1,0);}
   if(k>m)for(auto&b:x)b=!b;next_++;if((int)x.size()!=cc*(w+1)+rho||corre(x,w,k)!=f(x.size(),w,k))ext++;
   // vecinas de la extrema: cambiar 1 a 3 bits
   for(int t=0;t<3;t++){V y=x;for(int h=0;h<=t;h++)y[R()%y.size()]^=1;corre(y,w,k);}}
  for(int t=0;t<rep;t++){int n=w+R()%(5*w+5);V x(n);int modo=R()%3;double p=(double)k/w+((int)(R()%5)-2)*0.05;for(int i=0;i<n;i++)x[i]=modo==0?R()%2:modo==1?(R()%1000<1000*p):(i>=w+1?(R()%12?x[i-w-1]:R()%2):R()%2);corre(x,w,k);}}
 printf("w%d-%d cadenas %ld (extremas %ld) | fallos: lema1 %ld lema2 %ld cota %ld extremas %ld\n",w0,w1,ncad,next_,lem1,lem2,cota,ext);}
