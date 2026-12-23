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
extern "C" int directo(int n,const float*w,const float*x){
 Key best={-INFINITY,-1};
 for(int i=0;i<n;++i)best=max(best,Key{exact(w+i*D,x),i});
 return best.i;
}
// Four vectors per 192 bytes. Separate 64-byte chunks to avoid lane permutations.
static inline int dot6(const uint8_t* p,const uint8_t* x){
 __m512i acc=_mm512_setzero_si512(),mask=_mm512_set1_epi8(63);
 for(int j=0;j<2;j++,p+=192,x+=256){
  auto a=_mm512_loadu_si512(p),b=_mm512_loadu_si512(p+64),c=_mm512_loadu_si512(p+128);
  auto d=_mm512_ternarylogic_epi32(_mm512_srli_epi16(a,6)&_mm512_set1_epi8(3),
            _mm512_srli_epi16(b,4)&_mm512_set1_epi8(12),
            _mm512_srli_epi16(c,2)&_mm512_set1_epi8(48),0xfe);
  acc=_mm512_dpbusd_epi32(acc,_mm512_load_si512(x),a&mask);
  acc=_mm512_dpbusd_epi32(acc,_mm512_load_si512(x+64),b&mask);
  acc=_mm512_dpbusd_epi32(acc,_mm512_load_si512(x+128),c&mask);
  acc=_mm512_dpbusd_epi32(acc,_mm512_load_si512(x+192),d);
 }
 return _mm512_reduce_add_epi32(acc);
}
extern "C" int elegir(int n,const float*u,const float*x,const uint8_t*packed,const double*m,
 const int*sum,const int*off,const int*col,const int*delta,int*stat){
 alignas(64) uint8_t high[D],low[D];
 double xmax=0,norm=0,e1=0,e2=0;
 for(int j=0;j<D;j++){xmax=max(xmax,abs(double(x[j])));norm+=double(x[j])*x[j];}
 if(xmax==0){stat[0]=stat[1]=0;return 0;}
 double sx=xmax?xmax/32000:1.;
 double loss=INFINITY;
 for(int k=28000;k<=32384;k+=128){
  double step=xmax/k,err=0;
  for(int j=0;j<D;j++){int z=lrint(x[j]/step),h=(z+32896)/256-128;double r=x[j]-h*256*step;err+=r*r;}
  if(err<loss){loss=err;sx=step;}
 }
 int sh=0,sl=0;
 for(int j=0;j<D;j++){
  int z=lrint(x[j]/sx),h=(z+32768+128)/256-128;
  high[j]=h+128;low[j]=z-h*256+128;
  sh+=high[j];sl+=low[j];
  double r=x[j]-h*256*sx,t=x[j]-z*sx;e1+=r*r;e2+=t*t;
 }
 norm=sqrt(norm);e1=sqrt(e1);e2=sqrt(e2);
 double ux=exact(u,x);
 auto dot=[&](int i,const uint8_t* v,int s){
  int r=dot6(packed+i*384,v)-32*s-128*sum[i];
  for(int k=off[i];k<off[i+1];k++)r+=delta[k]*v[col[k]];
  return r;
 };
 Key floor={-INFINITY,-1};
 struct Row {Key upper;int a;int level;bool operator<(const Row& x)const{return upper<x.upper;}};
 vector<Row> pool;pool.reserve(512);
 for(int i=0;i<n;i++){
  int a=dot(i,high,sh);
  double z=256.*a*sx*m[4*i]+ux*m[4*i+3],gap=norm*m[4*i+1]+e1*m[4*i+2]+1e-4;
  floor=max(floor,Key{z-gap,i});
  if(!(Key{z+gap,i}<floor))pool.push_back({{z+gap,i},a,0});
 }
 stat[0]=stat[1]=0;
 make_heap(pool.begin(),pool.end());
 while(!pool.empty()){
  auto r=pool.front();
  if(!(floor<r.upper))break;
  int i=r.upper.i;
  pop_heap(pool.begin(),pool.end());pool.pop_back();
  if(i==floor.i && (pool.empty()||!(floor<pool.front().upper)))break;
  if(r.level==0){
   auto full=256LL*r.a+dot(i,low,sl);stat[0]++;
   double z=full*sx*m[4*i]+ux*m[4*i+3],gap=norm*m[4*i+1]+e2*m[4*i+2]+1e-4;
   floor=max(floor,Key{z-gap,i});
   pool.push_back({min(r.upper,Key{z+gap,i}),0,1});
   push_heap(pool.begin(),pool.end());continue;
  }
  stat[1]++;int q[D];auto p=packed+384*i;
  for(int j=0;j<D;j++){
   int t=j%256;auto a=p+192*(j/256)+t%64;
   q[j]=(t<192?a[t/64*64]&63:(a[0]>>6)|((a[64]>>6)<<2)|((a[128]>>6)<<4))-32;
  }
  for(int j=off[i];j<off[i+1];j++)q[col[j]]+=delta[j];
  float w[D];
  for(int j=0;j<D;j++)w[j]=q[j]*float(m[4*i])+float(m[4*i+3])*u[j];
  floor=max(floor,Key{exact(w,x),i});
 }
 return floor.i;
}
