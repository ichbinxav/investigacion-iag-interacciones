// Capa de salida: lectura completa en 8 bits frente a resumen + apertura de filas. Un hilo, NEON.
#include <arm_neon.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#define N 896
#define K 64
double ahora(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
static inline int32_t punto(const int8_t*w,const int8_t*h){
  int32x4_t a=vdupq_n_s32(0),b=a,c=a,d=a;
  for(int j=0;j<N;j+=64){a=vdotq_s32(a,vld1q_s8(w+j),vld1q_s8(h+j));b=vdotq_s32(b,vld1q_s8(w+j+16),vld1q_s8(h+j+16));
    c=vdotq_s32(c,vld1q_s8(w+j+32),vld1q_s8(h+j+32));d=vdotq_s32(d,vld1q_s8(w+j+48),vld1q_s8(h+j+48));}
  return vaddvq_s32(vaddq_s32(vaddq_s32(a,b),vaddq_s32(c,d)));}
// referencia: ganador de S_i*hs*<W_i,h> + ruido_i
int completa(int V,const int8_t*W,const float*S,const int8_t*h,float hs,const float*ru,double*mejor){
  int g=-1;double m=-1e300;for(int i=0;i<V;i++){double y=(double)S[i]*hs*punto(W+(size_t)i*N,h);if(ru)y+=ru[i];if(y>m){m=y;g=i;}}*mejor=m;return g;}
// resumen
void resumen(int V,const uint8_t*Q,const float*al,const int8_t*A,const int8_t*hr,float hrs,const int16_t*a,float as,float*out){
  int32_t s=0;for(int j=0;j<N;j++)s+=hr[j];const uint8x16_t tres=vdupq_n_u8(3);
  for(int i=0;i<V;i++){const uint8_t*q=Q+(size_t)i*224;int32x4_t x0=vdupq_n_s32(0),x1=x0,x2=x0,x3=x0;
    for(int b=0;b<14;b++){uint8x16_t v=vld1q_u8(q+16*b);const int8_t*p=hr+64*b;
      x0=vdotq_s32(x0,vreinterpretq_s8_u8(vandq_u8(v,tres)),vld1q_s8(p));
      x1=vdotq_s32(x1,vreinterpretq_s8_u8(vandq_u8(vshrq_n_u8(v,2),tres)),vld1q_s8(p+16));
      x2=vdotq_s32(x2,vreinterpretq_s8_u8(vandq_u8(vshrq_n_u8(v,4),tres)),vld1q_s8(p+32));
      x3=vdotq_s32(x3,vreinterpretq_s8_u8(vshrq_n_u8(v,6)),vld1q_s8(p+48));}
    int32_t c=2*vaddvq_s32(vaddq_s32(vaddq_s32(x0,x1),vaddq_s32(x2,x3)))-3*s;
    int32x4_t y=vdupq_n_s32(0);const int8_t*r=A+(size_t)i*K;
    for(int j=0;j<K;j+=16){int8x16_t v=vld1q_s8(r+j);int16x8_t l=vmovl_s8(vget_low_s8(v)),u=vmovl_s8(vget_high_s8(v)),e=vld1q_s16(a+j),f=vld1q_s16(a+j+8);
      y=vmlal_s16(y,vget_low_s16(l),vget_low_s16(e));y=vmlal_high_s16(y,l,e);y=vmlal_s16(y,vget_low_s16(u),vget_low_s16(f));y=vmlal_high_s16(y,u,f);}
    out[i]=al[i]*hrs*c+as*vaddvq_s32(y);}}
typedef struct{float v;int i;}par;
static int cmp(const void*a,const void*b){float x=((par*)a)->v,y=((par*)b)->v;return (x<y)-(x>y);}
// abre por orden de V=ap+tau*r*nh hasta certificar. Devuelve el ganador
int abre(int V,const int8_t*W,const float*S,const int8_t*h,float hs,const float*ap,const float*r,float t,const float*ru,par*L,int*abiertas){
  float mx=-INFINITY;int g=0;for(int i=0;i<V;i++){float v=ap[i]+t*r[i]+(ru?ru[i]:0);if(v>mx){mx=v;g=i;}}
  double m=(double)S[g]*hs*punto(W+(size_t)g*N,h)+(ru?ru[g]:0);int n=0,pr=g,ab=1;
  for(int i=0;i<V;i++){float v=ap[i]+t*r[i]+(ru?ru[i]:0);if(v>m&&i!=pr){L[n].v=v;L[n++].i=i;}}
  qsort(L,n,sizeof(par),cmp);
  for(int k=0;k<n&&L[k].v>m;k++){int i=L[k].i;double y=(double)S[i]*hs*punto(W+(size_t)i*N,h)+(ru?ru[i]:0);ab++;if(y>m||(y==m&&i<g)){m=y;g=i;}}
  *abiertas=ab;return g;}
