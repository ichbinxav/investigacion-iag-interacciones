#include <immintrin.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
constexpr int D=512;
struct Key {
 double v; int i;
 bool operator<(const Key& b)const{return v<b.v||(v==b.v&&i>b.i);}
};
static inline double exact(const float* w,const float* x){
 __m512d s=_mm512_setzero_pd();
 for(int j=0;j<D;j+=8)s=_mm512_fmadd_pd(_mm512_cvtps_pd(_mm256_loadu_ps(w+j)),_mm512_cvtps_pd(_mm256_loadu_ps(x+j)),s);
 return _mm512_reduce_add_pd(s);
}
struct Best {
 Key a[4]={{-INFINITY,-1},{-INFINITY,-1},{-INFINITY,-1},{-INFINITY,-1}};
 void add(Key k){if(a[3]<k)for(int j=0;j<4;j++)if(a[j]<k)swap(a[j],k);}
 void save(int*out){for(int j=0;j<3;j++)out[j]=a[j].i;
 out[3]=0;for(int j=0;j<3;j++)if(a[j].v-a[j+1].v<=2e-6)out[3]=1;}
};
extern "C" void direct(int n,const float*W,const float*x,int*out){
 Best b;for(int i=0;i<n;i++)b.add({exact(W+i*D,x),i});b.save(out);
}
extern "C" void run(int n,const float*W,const float*x,const float*u,const int8_t*q,
 const double*m,const int*idx,const double*bound,int*out){
 Best b;double xmax=0,nx=0;
 for(int i=0;i<D;i++){xmax=max(xmax,abs(double(x[i])));nx+=double(x[i])*x[i];}
 nx=sqrt(nx);
 double step=xmax?xmax/32000:1,err=0,ux=exact(u,x);
 alignas(64) uint8_t high[D],low[D];
 for(int j=0;j<D;j++){
  int z=lrint(x[j]/step),h=(z+32896)/256-128;
  high[j]=h+128;low[j]=z-h*256+128;
  double t=x[j]-z*step;err+=t*t;
 }
 err=sqrt(err);
 int scanned=0,blocks=0,full=0;
 for(int i=0;i<64;i++)b.add({exact(W+i*D,x),i});
 for(int i=0;i<n-64;i+=16){
  if(bound[i/16]*nx+1e-5<b.a[2].v)break;
  scanned+=16;
  double up[16],mx=-INFINITY;
  for(int j=i;j<i+16;j++){
   __m512i h=_mm512_setzero_si512(),l=h;
   for(int k=0;k<D;k+=64){
    auto v=_mm512_loadu_si512(q+j*D+k);
    h=_mm512_dpbusd_epi32(h,_mm512_load_si512(high+k),v);
    l=_mm512_dpbusd_epi32(l,_mm512_load_si512(low+k),v);
   }
   auto r=m+5*j;
   double dot=256.*_mm512_reduce_add_epi32(h)+_mm512_reduce_add_epi32(l)-r[4];
   double z=dot*step*r[0]+ux*r[3];
   up[j-i]=z+nx*r[1]+err*r[2]+1e-5;
   mx=max(mx,up[j-i]);
  }
  if(mx<b.a[2].v)continue;
  blocks++;
  for(int j=i;j<i+16;j++)if(up[j-i]>=b.a[2].v){
   int id=idx[j];full++;b.add({exact(W+id*D,x),id});
  }
 }
 b.save(out);out[4]=scanned+64;out[5]=blocks;out[6]=full+64;
}
extern "C" void single(int n,const float*W,const float*x,int*out){
 Best b;
 for(int i=0;i<n;i++){
  __m512 s=_mm512_setzero_ps();
  for(int j=0;j<D;j+=16)s=_mm512_fmadd_ps(_mm512_loadu_ps(W+i*D+j),_mm512_loadu_ps(x+j),s);
  b.add({_mm512_reduce_add_ps(s),i});
 }
 b.save(out);
}
