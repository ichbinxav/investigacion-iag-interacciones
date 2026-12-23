#include <immintrin.h>
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <limits>
using namespace std;
constexpr int D=512;
struct Item {double hi; int i; bool operator<(const Item& o)const{return hi<o.hi||(hi==o.hi&&i>o.i);}};
static inline double exact(const float* w,const float* x){
 __m512d s=_mm512_setzero_pd();
 for(int j=0;j<D;j+=8)s=_mm512_fmadd_pd(_mm512_cvtps_pd(_mm256_loadu_ps(w+j)),_mm512_cvtps_pd(_mm256_loadu_ps(x+j)),s);
 return _mm512_reduce_add_pd(s);
}
extern "C" int full(int n,const float*w,const float*x){
 Item best={-INFINITY,-1};
 for(int i=0;i<n;++i)best=max(best,Item{exact(w+i*D,x),i});
 return best.i;
}
extern "C" int select3(int n,const float*u,const float*x,const int8_t*q,const double*meta,const int*sum,int*stats){
 alignas(64) uint8_t low[D],high[D],top[D];
 double xmax=0,norm=0,err=0;
 for(int j=0;j<D;j++){xmax=max(xmax,abs(double(x[j])));norm+=double(x[j])*x[j];}
 double sx=xmax?xmax/4000000:1.;
 for(int j=0;j<D;j++){
  int z=lrint(x[j]/sx);double d=x[j]-z*sx;err+=d*d;
  z+=4194304;low[j]=z&255;high[j]=(z>>8)&255;top[j]=z>>16;
 }
 norm=sqrt(norm);err=sqrt(err);
 double ux=exact(u,x);
 vector<Item> cand;cand.reserve(512);
 Item floor={-INFINITY,-1},runner=floor,proxy=floor;
 for(int i=0;i<n;++i){
  __m512i a=_mm512_setzero_si512(),b=a,c=a;
  for(int j=0;j<D;j+=64){
   auto v=_mm512_loadu_si512(q+i*D+j);
   a=_mm512_dpbusd_epi32(a,_mm512_load_si512(low+j),v);
   c=_mm512_dpbusd_epi32(c,_mm512_load_si512(top+j),v);
   b=_mm512_dpbusd_epi32(b,_mm512_load_si512(high+j),v);
  }
  int64_t dot=int64_t(_mm512_reduce_add_epi32(a))+256LL*_mm512_reduce_add_epi32(b)+65536LL*_mm512_reduce_add_epi32(c)-4194304LL*sum[i];
  double mid=dot*sx*meta[4*i]+ux*meta[4*i+3];
  double gap=norm*meta[4*i+1]+err*meta[4*i+2]+1e-4;
  Item l={mid-gap,i},u={mid+gap,i};proxy=max(proxy,Item{mid,i});
  if(floor<l){runner=floor;floor=l;}else runner=max(runner,l);
  if(!(u<floor))cand.push_back(u);
 }
 // Discard obsolete candidates and check dominance without opening a row.
 cand.erase(remove_if(cand.begin(),cand.end(),[&](Item a){return a<floor;}),cand.end());
 stats[0]=0;stats[1]=proxy.i;
 if(cand.size()==1)return floor.i;
 make_heap(cand.begin(),cand.end());
 Item best={-INFINITY,-1};
 while(!cand.empty()){
  if(cand.front()<best)break;
  int i=cand.front().i;
  pop_heap(cand.begin(),cand.end());cand.pop_back();
  alignas(64) float row[D];
  for(int j=0;j<D;++j)row[j]=q[i*D+j]*float(meta[4*i])+float(meta[4*i+3])*u[j];
  double v=exact(row,x);++stats[0];
  best=max(best,Item{v,i});
 }
 return best.i;
}
