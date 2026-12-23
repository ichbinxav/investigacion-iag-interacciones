#include "exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <array>
using std::max;
namespace {
constexpr int N=512, K=64, B=16;
constexpr int RU=_MM_FROUND_TO_POS_INF|_MM_FROUND_NO_EXC;
constexpr int RD=_MM_FROUND_TO_NEG_INF|_MM_FROUND_NO_EXC;
template<int R=RU> inline double add(double x,double y){
 return _mm_cvtsd_f64(_mm_add_round_sd(_mm_set_sd(x),_mm_set_sd(y),R));
}
template<int R=RU> inline double mul(double x,double y){
 return _mm_cvtsd_f64(_mm_mul_round_sd(_mm_set_sd(x),_mm_set_sd(y),R));
}
inline double root(double x){
 auto a=_mm_set_sd(x);return _mm_cvtsd_f64(_mm_sqrt_round_sd(a,a,RU));
}
inline double sq(double x){return mul(x,x);}
struct Meta {
 double hi[8],lo[8],err[8],qnorm[8],scale[8];
 int adjust[8],id[8];
};
struct Block {
 double high=-INFINITY,low=INFINITY,norm=0,base=-INFINITY,rmin=INFINITY;
 void include(double hi,double lo,double r){
  high=max(high,hi);low=std::min(low,lo);norm=max(norm,r);
  base=max(base,add(hi,mul(.125,r)));rmin=std::min(rmin,r);
 }
 double upper(double h,double offset,double v)const{
  double up=add(mul(h,h<0?low:high),mul(v,norm));
  if(h>0){
   double t=add(v,-.125*h);
   up=std::min(up,add(mul(h,base),mul(t,t<0?rmin:norm)));
  }
  return add(offset,up);
 }
};
struct alignas(64) Code {int8_t c[512];};
struct Envelope {
 float y[9][9]={};
 void include(double hi,double a,double b){
   for(int j=0;j<=8;j++)for(int k=0;k<=8;k++){
     double val=add(hi,add(mul(a,j/32.),mul(b,k/32.)));
     if(val>y[j][k]){
       if(val>std::numeric_limits<float>::max())y[j][k]=INFINITY;
       else {float v=float(val); y[j][k]=v<val?std::nextafter(v,INFINITY):v;}
     }
   }
 }
 double upper(double h,double offset,double a,double b)const{
   if(h<=0 || a>h*.25 || b>h*.25)return INFINITY;
   int j=std::min(7,int(32*a/h)),k=std::min(7,int(32*b/h));
   double x0=add((j+1)*h,-32*a),x1=add(32*a,-j*h);
   double y0=add((k+1)*h,-32*b),y1=add(32*b,-k*h);
   if(std::min({x0,x1,y0,y1})<0 || !std::isfinite(y[j+1][k+1]))return INFINITY;
   auto f=[&](int i){return add(mul(y0,y[i][k]),mul(y1,y[i][k+1]));};
   double top=add(mul(x0,f(j)),mul(x1,f(j+1)));
   auto d=_mm_div_round_sd(_mm_set_sd(top),_mm_set_sd(h),RU);
   return add(offset,_mm_cvtsd_f64(d));
 }
};
struct Index {
 const float *W;
 int n;
 float u[N],m[N];
 double maxa=0;
 std::vector<Code> codes;
 std::vector<Meta> metas;
 std::vector<Block> blocks,parents;std::vector<Envelope> suffix;
 Index(int size,const float* w,const float* d,const float* center,const int* order):
 W(w),n(size),codes(size-K),metas((size-K)/8),blocks((size-K)/B),parents((size-K-1)/256+1),suffix(parents.size()){
  std::copy_n(d,N,u);std::copy_n(center,N,m);
  for(int p=0;p<n-K;p++){
   int i=order[p];auto row=W+size_t(i)*N;
   auto &b=blocks[p/B];auto &r=metas[p/8];auto &code=codes[p];int k=p%8;
   double lo=0,hi=0,a0=0;
   for(int j=0;j<N;j++){
    double prod=double(row[j])*u[j];
    lo=add<RD>(lo,prod);hi=add(hi,prod);
    a0+=(double(row[j])-m[j])*u[j];
   }
   float a=std::abs(a0)<1.e30?float(a0):0.f;
   maxa=max(maxa,std::abs(double(a)));
   double sub[2]={},norm=0,L[N],H[N];
   for(int j=0;j<N;j++){
    double t=-double(a)*u[j];
    L[j]=add<RD>(add<RD>(row[j],-m[j]),t);
    H[j]=add(add(row[j],-m[j]),t);
    sub[j/256]=add(sub[j/256],max(sq(L[j]),sq(H[j])));
    norm=add(norm,max(sq(L[j]),sq(H[j])));
   }
   suffix[p/256].include(hi,root(sub[0]),root(sub[1]));b.include(hi,lo,root(norm)); parents[p/256].include(hi,lo,root(norm));
   double peak=0;
   for(int j=0;j<N;j++)peak=max(peak,max(std::abs(L[j]),std::abs(H[j])));
   float s=float(peak/127);
   int sum=0,sum2=0;double err=0;
   for(int j=0;j<N;j++){
    int q=s?int(std::clamp(std::nearbyint(H[j]/s),-127.,127.)):0;
    code.c[j]=q;sum+=q;sum2+=q*q;
    double t=-double(s)*q;
    err=add(err,max(sq(add<RD>(L[j],t)),sq(add(H[j],t))));
   }
   r.hi[k]=hi;r.lo[k]=lo;r.err[k]=root(err);r.qnorm[k]=mul(s,root(sum2));
   r.scale[k]=s;r.adjust[k]=128*sum;r.id[k]=i;
  }
  for(int j=int(suffix.size())-2;j>=0;j--)
    for(int k=0;k<9;k++)for(int l=0;l<9;l++)suffix[j].y[k][l]=max(suffix[j].y[k][l],suffix[j+1].y[k][l]);
 }
};
void save(xi::Top& t,int*out){
 for(int i=0;i<3;i++)out[i]=t.id(i);
 out[3]=t.fallbacks();
}
}
extern "C" Index* build(int n,const float*w,const float*u,const float*m,const int*order){
 if(!xi::Top::environment_ok() || n<=K || (n-K)%B)return nullptr;
 // Caller supplies finite binary32 data, |u|<=1, and a permutation of [K,n).
 return new Index(n,w,u,m,order);
}
extern "C" void release(Index* p){delete p;}
struct State {
 xi::Top top;
 double h,offset,step,err,norm,a1,a2;
 int limit;
 alignas(64) uint8_t bytes[N];
 void cut(const Index *p,int start){
   int l=start/256,r=(limit+255)/256;
   while(l<r){
    int mid=(l+r)/2;
    if(p->suffix[mid].upper(h,offset,a1,a2)<top.floor())r=mid;
    else l=mid+1;
   }
   limit=std::min(limit,256*l);
 }
 bool init(const Index* p,const float*x){
 double h0=0;
 for(int j=0;j<N;j++){
  if(!std::isfinite(x[j]))return false;
  h0+=double(p->u[j])*x[j];
 }
 // h is a choice of origin, not a dot product that needs an error bound.
 h=std::abs(h0)<1.e30?double(float(h0)):0.;
 for(int i=0;i<K;i++)top.add(i,p->W+size_t(i)*N,x);
 double sub[2]={},L[N],H[N],mx=0,ulo=0,uhi=0;
 for(int j=0;j<N;j++){
  double u=p->u[j],m=p->m[j],a=-u*h;
  double l=L[j]=add<RD>(x[j],a),r=H[j]=add(x[j],a);
  sub[j/256]=add(sub[j/256],max(sq(l),sq(r)));
  norm=add(norm,max(sq(l),sq(r)));
  mx=max(mx,max(std::abs(l),std::abs(r)));
  offset=add(offset,mul(m,m<0?l:r));
  uhi=add(uhi,mul(u,u<0?l:r));
  ulo=add<RD>(ulo,mul<RD>(u,u<0?r:l));
 }
 offset=add(offset,mul(p->maxa,max(-ulo,uhi)));
 norm=root(norm);
 auto z=bytes;
 step=mx?mx/127:1;err=0;int sum=0;
 for(int j=0;j<N;j++){
  int b=std::clamp(int(std::lrint(H[j]/step)),-127,127);
  z[j]=128+b;sum+=z[j];
  err=add(err,max(sq(add<RD>(L[j],mul<RD>(step,-b))),sq(add(H[j],mul(step,-b)))));
 }
 err=root(err);

 a1=root(sub[0]);a2=root(sub[1]);limit=p->n-K;
 cut(p,0);return true;
 }
};
template<int T>
int run(const Index*p,const float*x,int*out){
 State st[T]{};
 int full=K*T,read=0,logical=0,families=0,initial=0;
 for(int k=0;k<T;k++){
  if(!st[k].init(p,x+k*N))return -2;
  initial+=p->n-K-st[k].limit;
 }
 for(int i=0;i<p->n-K;i+=256){
  bool active[T];int nactive=0;
  for(int k=0;k<T;k++){
    State &q=st[k];
    if(i==2048||i==16384||i==45056)q.cut(p,i);
    active[k]=i<q.limit && p->parents[i/256].upper(q.h,q.offset,q.norm)>=q.top.floor();
    nactive+=active[k];
  }
  if(!nactive)continue;
  families++;
  int end=std::min(i+256,p->n-K);read+=end-i;logical+=(end-i)*nactive;
  for(int j=i;j<end;j+=8){
    const auto &r=p->metas[j/8];
    alignas(32) int scores[T][8];
    for(int lane=0;lane<8;lane++){
      __m512i acc[T]={};
      auto code=p->codes[j+lane].c;
      for(int d=0;d<N;d+=64){
       auto row=_mm512_load_si512(code+d);
       #pragma GCC unroll 8
       for(int k=0;k<T;k++)acc[k]=_mm512_dpbusd_epi32(acc[k],_mm512_load_si512(st[k].bytes+d),row);
      }
      for(int k=0;k<T;k++)scores[k][lane]=_mm512_reduce_add_epi32(acc[k])-r.adjust[lane];
    }
    for(int k=0;k<T;k++)if(active[k]){
      auto &q=st[k];
      auto z=_mm512_cvtepi32_pd(_mm256_load_si256((__m256i*)scores[k]));
      auto f=[](const double*a,double b){return _mm512_mul_round_pd(_mm512_loadu_pd(a),_mm512_set1_pd(b),RU);};
      auto up=_mm512_add_round_pd(_mm512_set1_pd(q.offset),f(q.h<0?r.lo:r.hi,q.h),RU);
      auto v=_mm512_mul_round_pd(z,_mm512_set1_pd(q.step),RU);
      up=_mm512_add_round_pd(up,_mm512_mul_round_pd(v,_mm512_loadu_pd(r.scale),RU),RU);
      up=_mm512_add_round_pd(up,f(r.err,q.norm),RU);
      up=_mm512_add_round_pd(up,f(r.qnorm,q.err),RU);
      unsigned mask=_mm512_cmp_pd_mask(up,_mm512_set1_pd(q.top.floor()),_CMP_GE_OQ);
      while(mask){
        int l=__builtin_ctz(mask);mask&=mask-1;
        int id=r.id[l];q.top.add(id,p->W+size_t(id)*N,x+k*N);full++;
      }
    }
  }
 }
 for(int k=0;k<T;k++)save(st[k].top,out+4*k);
 out[32]=full;out[33]=read;out[34]=logical;out[35]=families;out[36]=initial;
 return 0;
}
extern "C" int rank15(const Index*p,const float*x,int*out,int n){
 if(!xi::Top::environment_ok())return -1;
 if(n==8)return run<8>(p,x,out);
 if(n==1)return run<1>(p,x,out);
 if(n==7)return run<7>(p,x,out);
 return -3;
}
