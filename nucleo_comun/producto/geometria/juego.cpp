// Juego exacto: peor exceso optimo R y peor numero de lecturas D, por fuerza bruta en 3^n estados.
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace std; typedef unsigned char u8;
int n; vector<vector<int>> W; int p3[20];
void juega(const char*nom,int k,int cotaInf,int cotaSup){
  int w=W[0].size(),m=w-k+1; int S=p3[n];
  vector<u8> dec(S),A(S,99),Bm(S,99),V(S),D(S); int dg[20];
  auto dig=[&](int s){for(int i=0;i<n;i++){dg[i]=s%3;s/=3;}};
  for(int s=0;s<S;s++){dig(s);bool ok=true;for(auto&e:W){int u=0,z=0;for(int v:e){u+=dg[v]==2;z+=dg[v]==1;}if(u<k&&z<m){ok=false;break;}}
    dec[s]=ok; int sz=0; for(int i=0;i<n;i++)sz+=dg[i]>0;
    if(ok){A[s]=sz;for(int i=0;i<n;i++)if(dg[i])A[s]=min(A[s],A[s-dg[i]*p3[i]]);}}
  for(int s=S-1;s>=0;s--){dig(s);bool full=true;int b=99;for(int i=0;i<n;i++)if(!dg[i]){full=false;b=min(b,(int)min(Bm[s+p3[i]],Bm[s+2*p3[i]]));}
    Bm[s]=full?A[s]:b;
    int sz=0; for(int i=0;i<n;i++)sz+=dg[i]>0;
    if(dec[s]){V[s]=sz-Bm[s];D[s]=sz;}
    else{int bv=99,bd=99;for(int i=0;i<n;i++)if(!dg[i]){bv=min(bv,(int)max(V[s+p3[i]],V[s+2*p3[i]]));bd=min(bd,(int)max(D[s+p3[i]],D[s+2*p3[i]]));}V[s]=bv;D[s]=bd;}}
  // leer todo: peor exceso = n - min C
  printf("%s n=%d w=%d k=%d | inf=%d R=%d sup=%d leer_todo=%d | peor_lecturas=%d %s\n",nom,n,w,k,cotaInf,V[0],cotaSup,n-Bm[0],D[0],(V[0]<cotaInf||V[0]>cotaSup)?"FALLO":"ok");fflush(stdout);
}
void rej(int H,int L,int a,int b){n=H*L;W.clear();for(int i=0;i+a<=H;i++)for(int j=0;j+b<=L;j++){vector<int>e;for(int x=0;x<a;x++)for(int y=0;y<b;y++)e.push_back((i+x)*L+j+y);W.push_back(e);}
  int w=a*b;for(int k=1;k<=w;k++){int m=w-k+1,d=max(k,m)-1,mu=min(k,m);char s[60];sprintf(s,"rejilla %dx%d vent %dx%d",H,L,a,b);
   juega(s,k,d*((H+1)/(a+1))*((L+1)/(b+1)),n-mu*(H/a)*(L/b));}}
void arbol(int br,int niv,int w){W.clear();vector<int>par{-1},pr{0};int ini=0;for(int l=1;l<niv;l++){int fin=par.size();for(int u=ini;u<fin;u++)for(int c=0;c<br;c++){par.push_back(u);pr.push_back(l);}ini=fin;}
  n=par.size();for(int v=0;v<n;v++)if(pr[v]>=w-1){vector<int>e;int u=v;for(int i=0;i<w;i++){e.push_back(u);u=par[u];}W.push_back(e);}
  for(int k=1;k<=w;k++){int d=max(k,w-k+1)-1;// t = nodos a altura w-1 sobre las hojas (mas niveles separados w+1)
   int t=0;for(int l=niv-w;l>=0;l-=w+1){int c=1;for(int i=0;i<l;i++)c*=br;t+=c;}
   char s[60];sprintf(s,"arbol %d-ario %d niveles",br,niv);juega(s,k,d*t,n);}}
int main(){p3[0]=1;for(int i=1;i<20;i++)p3[i]=p3[i-1]*3;
 rej(1,7,1,3);rej(2,2,2,2);rej(2,3,2,2);rej(3,3,2,2);rej(2,5,2,2);rej(3,4,2,2);rej(2,6,2,3);rej(3,4,2,3);rej(2,6,2,2);
 arbol(2,3,2);arbol(2,3,3);arbol(3,3,2);arbol(3,3,3);}
