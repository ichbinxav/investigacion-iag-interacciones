// Juego estable de XLIV en un bloque de k<=7 posiciones (intervalos de cualquier longitud).
// exceso(x,H) = #{si con >=2 unos} + suma por racha de ceros (|no de la racha| - min_i c_i).
// Los "si" se cobran al preguntar; de los "no" se guardan c_i (veces cubierta) y n (total) por tramo conocido.
#include <cstdint>
#include <vector>
#include <unordered_map>
#include <cstring>
using namespace std; typedef unsigned __int128 S; typedef long long ll;
struct K{S s;uint64_t c;bool operator==(const K&o)const{return s==o.s&&c==o.c;}};
struct H{size_t operator()(const K&k)const{uint64_t a=(uint64_t)k.s*0x9E3779B97F4A7C15ull^(uint64_t)(k.s>>64)*0xC2B2AE3D27D4EB4Full^k.c*0x165667B19E3779F9ull;return a^(a>>29);}};
int n,nq,lo[40],hi[40];S sin_[40],dos[40];
struct A{int q,no,si;}; vector<vector<A>> ar; vector<S> cj; vector<int> hoja,hx; unordered_map<K,int,H> M; size_t tope; bool lleno;
int bit1(S s){return (uint64_t)s?__builtin_ctzll((uint64_t)s):64+__builtin_ctzll((uint64_t)(s>>64));}
uint64_t C(uint64_t c,int i){return c>>(4*i)&15;}
int exc(int x,uint64_t c){int t=0,i=0;while(i<n){if(x>>i&1){i++;continue;}int m=99,N=0;while(i<n&&!(x>>i&1)){m=min(m,(int)C(c,i));N+=C(c,8+i);i++;}t+=N-m;}return t;}
int nodo(S s,uint64_t c){ if(lleno)return 0; 
 K k{s,c};auto it=M.find(k);if(it!=M.end())return it->second;
 if(M.size()>=tope){lleno=true;return 0;}
 int id=-1; vector<A> v;
 if(!(s&(s-1))){int x=bit1(s);id=cj.size();cj.push_back(s);ar.push_back(v);hoja.push_back(exc(x,c));hx.push_back(x);M[k]=id;return id;}
 for(int q=0;q<nq;q++){S a=s&sin_[q],b=s&~sin_[q];if(!a||!b)continue;
  uint64_t e=c;for(int i=lo[q];i<=hi[q];i++)e+=1ull<<4*i;
  // total del tramo de ceros conocidos en la posicion mas a la izquierda del tramo
  int L=lo[q],R=hi[q];while(L>0&&C(e,L-1))L--;while(R<n-1&&C(e,R+1))R++;
  int N=1;for(int i=L;i<=R;i++){N+=C(e,8+i);e&=~(15ull<<(32+4*i));}
  e|=(uint64_t)N<<(32+4*L); int x=nodo(a,e),y=nodo(b,c); if(lleno)return 0; v.push_back({q,x,y});}
 id=cj.size();cj.push_back(s);ar.push_back(v);hoja.push_back(-1);hx.push_back(0);M[k]=id;return id;}
int raiz; vector<double> V; vector<ll> W; vector<int> mej;
extern "C" ll construye(int k,ll t){n=k;nq=0;tope=t;lleno=false;ar.clear();cj.clear();hoja.clear();hx.clear();M.clear();
 for(int a=0;a<n;a++)for(int b=a;b<n;b++){lo[nq]=a;hi[nq]=b;sin_[nq]=dos[nq]=0;for(int x=0;x<1<<n;x++){int c=__builtin_popcount(x>>a&((1<<(b-a+1))-1));if(!c)sin_[nq]|=(S)1<<x;if(c>1)dos[nq]|=(S)1<<x;}nq++;}
 S u=0;for(int x=0;x<1<<n;x++)u|=(S)1<<x;raiz=nodo(u,0);ll r=lleno?-1:(ll)cj.size();M.clear();return r;}
// tablas por bytes para sumar pesos de un conjunto
static ll tb[16][256];
static inline ll suma(S s){ll r=0;for(int b=0;s;b++,s>>=8)r+=tb[b][(int)(s&255)];return r;}
extern "C" ll mejor(const ll*w,double*col){for(int b=0;b<16;b++)for(int m=0;m<256;m++){ll t=0;for(int i=0;i<8;i++)if(m>>i&1&&b*8+i<(1<<n))t+=w[b*8+i];tb[b][m]=t;}
 size_t N=cj.size();W.assign(N,0);mej.assign(N,-1);
 for(size_t i=0;i<N;i++){if(hoja[i]>=0){W[i]=w[hx[i]]*hoja[i];continue;}ll m=1ll<<62;for(size_t j=0;j<ar[i].size();j++){A&a=ar[i][j];ll v=W[a.no]+W[a.si];if(v>=m)continue;v+=suma(cj[i]&dos[a.q]);if(v<m){m=v;mej[i]=j;}}W[i]=m;}
 vector<int>p{raiz};for(int x=0;x<1<<n;x++)col[x]=0;
 while(!p.empty()){int i=p.back();p.pop_back();if(hoja[i]>=0){col[hx[i]]+=hoja[i];continue;}A&a=ar[i][mej[i]];S t=cj[i]&dos[a.q];for(int x=0;x<1<<n;x++)if(t>>x&1)col[x]++;p.push_back(a.no);p.push_back(a.si);}
 return W[raiz];}
