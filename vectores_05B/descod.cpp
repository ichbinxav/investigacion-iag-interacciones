// Coste de descodificar en CPU (un hilo): simbolos ya empaquetados -> valores (sin Hadamard) y Hadamard aparte
#include <arm_neon.h>
#include <chrono>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <random>
using C=std::chrono::steady_clock;static double s(C::time_point a){return std::chrono::duration<double>(C::now()-a).count();}
static void had(float*a){for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
int main(){const int G=8192,N=G*128,REP=60;std::mt19937 g(1);std::vector<uint8_t>u(G*16),f(G*16);for(auto&x:u)x=g();for(auto&x:f)x=g();std::vector<float>o(N);std::vector<uint8_t>cb(N/8*2);for(auto&x:cb)x=g();
 float T4[16],T64[256],T256[1024];for(auto&x:T4)x=g()%100;for(auto&x:T64)x=g()%100;for(auto&x:T256)x=g()%100;std::vector<float>D(2*256*8);for(auto&x:D)x=g()%100;float sum=0;
 // ventana: indice = (bits u de los v+1 ultimos simbolos, bit libre). planos de bits u y f
 auto rej=[&](int v,const float*T){auto t=C::now();for(int r=0;r<REP;r++){for(int k=0;k<G;k++){unsigned __int128 U;__builtin_memcpy(&U,&u[k*16],16);unsigned __int128 F;__builtin_memcpy(&F,&f[k*16],16);uint32_t p=(uint32_t)(U>>(128-v));/*circular*/float*q=&o[k*128];uint64_t a[2]={(uint64_t)U,(uint64_t)(U>>64)},b[2]={(uint64_t)F,(uint64_t)(F>>64)};uint32_t m=(1u<<v)-1;for(int w=0;w<2;w++)for(int i=0;i<64;i++){uint32_t c=(a[w]>>i&1)|((b[w]>>i&1)<<1);q[w*64+i]=T[(p<<2)|c];p=((p<<1)|(c&1))&m;}}sum+=o[r];}return s(t)/REP/N*1e9;};
 double a=rej(2,T4),b=rej(6,T64),c=rej(8,T256);auto t=C::now();for(int r=0;r<REP;r++){for(int k=0;k<N/8;k++){float32x4x2_t x=vld1q_f32_x2(&D[cb[2*k]*8]),y=vld1q_f32_x2(&D[2048+cb[2*k+1]*8]);vst1q_f32(&o[k*8],vaddq_f32(x.val[0],y.val[0]));vst1q_f32(&o[k*8+4],vaddq_f32(x.val[1],y.val[1]));}sum+=o[r];}double d=s(t)/REP/N*1e9;
 t=C::now();for(int r=0;r<REP;r++){for(int k=0;k<G;k++)had(&o[k*128]);for(auto&x:o)x*=1.f/12;sum+=o[r];}double h=s(t)/REP/N*1e9;
 printf("ns/peso (2 bits, 1 hilo, sin optimizar la rejilla): rejilla 4 est %.3f | 64 est %.3f | 256 est %.3f | AQLM 2x256 %.3f | Hadamard 128 %.3f (%g)\n",a,b,c,d,h,sum);}
