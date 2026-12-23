#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
static inline int dot(int n,const int8_t*q,const uint8_t*z){
 auto a=_mm512_setzero_si512();
 for(int j=0;j<n;j+=64)a=_mm512_dpbusd_epi32(a,_mm512_loadu_si512(z+j),_mm512_loadu_si512(q+j));
 return _mm512_reduce_add_epi32(a);
}
extern "C" int rank(int n,const float*x,const float*W,const int8_t*q0,const int8_t*q1,const int8_t*q2,
 const double*m,const uint8_t*z,const double*p,const int*ids,const double*f,int*out){
 if(!xi::Top::environment_ok())return -1;
 xi::Top top;
 int counts[4]={}; int families=0,meta=0;
 int seeds=std::min(n,64);
 for(int j=0;j<seeds;j++){int i=ids[j];top.add(i,W+size_t(i)*512,x);}
 for(int j=seeds;j<n;j++){
   if((j-64)%64==0){
      families++;auto g=f+6*size_t((j-64)/64);
      double bound=p[1]+p[0]*g[p[0]>=0?0:1]+p[2]*g[2]+g[3]*p[9]+g[4]*p[10]+g[5]*p[11]+0.001;
      if(bound<top.floor()){j+=63;continue;}
   }
   meta++;int i=ids[j];auto a=m+16*size_t(j);
   // All operands are in bounded domain. Fixed margin covers final FP64
   // products/additions; other errors separately bounded in preprocessing.
   double v=p[1]+p[0]*a[p[0]>=0?0:1]+p[2]*a[2]+0.001;
   double tail[3]={a[10]*p[9],a[11]*p[10],a[12]*p[11]};
   if(v+tail[0]+tail[1]+tail[2]<top.floor())continue;
   counts[0]++;
   auto eval=[&](int k,int n,const int8_t*q,const uint8_t*z){
      double s=a[4+k];
      return (dot(n,q,z)-a[13+k])*p[3+k]*s + a[7+k]*p[9+k]+(a[10+k]+a[7+k])*p[6+k];
   };
   v+=eval(0,256,q0+size_t(j)*256,z);
   if(v+tail[1]+tail[2]<top.floor())continue;
   counts[1]++;
   v+=eval(1,128,q1+size_t(j)*128,z+256);
   if(v+tail[2]<top.floor())continue;
   counts[2]++;
   v+=eval(2,128,q2+size_t(j)*128,z+384);
   if(v<top.floor())continue;
   counts[3]++;top.add(i,W+size_t(i)*512,x);
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);
 out[3]=top.fallbacks();for(int j=0;j<4;j++)out[4+j]=counts[j]+(j==3?seeds:0);
 out[8]=families;out[9]=meta;return 0;
}
extern "C" int environment(){return xi::Top::environment_ok();}
