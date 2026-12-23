// Filas Q4_K (144 B/bloque), Q5_K (176) y Q6_K (210) por n entradas. Mismos bytes que ggml; codigo propio.
#include <arm_neon.h>
#include <stdint.h>
#include <string.h>
#include <stdatomic.h>
#define N 3584
#define NB 14
typedef uint8_t u8;
static const int TB[7]={0,0,0,0,144,176,210};
static inline float hf(const u8*p){ float16_t h; memcpy(&h,p,2); return (float)h; }
static inline void esc(const u8*p,float*ls,float*lm){ for(int j=0;j<4;j++){ u8 u=p[j],v=p[4+j],w=p[8+j]; ls[j]=u&63; ls[4+j]=(w&15)|((u>>6)<<4); lm[j]=v&63; lm[4+j]=(w>>4)|((v>>6)<<4);} }
static inline void cod4(const u8*p,u8*q){ const uint8x16_t m=vdupq_n_u8(15); for(int g=0;g<4;g++)for(int i=0;i<2;i++){ uint8x16_t v=vld1q_u8(p+32*g+16*i); vst1q_u8(q+64*g+16*i,vandq_u8(v,m)); vst1q_u8(q+64*g+32+16*i,vshrq_n_u8(v,4)); } }
static inline void cod5(const u8*h,const u8*p,u8*q){ const uint8x16_t m=vdupq_n_u8(15),u=vdupq_n_u8(16); uint8x16_t H[2]={vld1q_u8(h),vld1q_u8(h+16)};
 for(int g=0;g<4;g++)for(int i=0;i<2;i++){ uint8x16_t v=vld1q_u8(p+32*g+16*i); vst1q_u8(q+64*g+16*i,vorrq_u8(vandq_u8(v,m),vandq_u8(vshlq_n_u8(H[i],4),u))); vst1q_u8(q+64*g+32+16*i,vorrq_u8(vshrq_n_u8(v,4),vandq_u8(vshlq_n_u8(H[i],3),u))); H[i]=vshrq_n_u8(H[i],2);} }
static inline void cod6(const u8*p,u8*q){ const uint8x16_t m=vdupq_n_u8(15),t=vdupq_n_u8(48); for(int g=0;g<2;g++)for(int i=0;i<2;i++){ const u8*b=p+64*g; uint8x16_t a=vld1q_u8(b+16*i),c=vld1q_u8(b+32+16*i),h=vld1q_u8(p+128+32*g+16*i); u8*o=q+128*g+16*i;
  vst1q_u8(o,vorrq_u8(vandq_u8(a,m),vandq_u8(vshlq_n_u8(h,4),t))); vst1q_u8(o+32,vorrq_u8(vandq_u8(c,m),vandq_u8(vshlq_n_u8(h,2),t))); vst1q_u8(o+64,vorrq_u8(vshrq_n_u8(a,4),vandq_u8(h,t))); vst1q_u8(o+96,vorrq_u8(vshrq_n_u8(c,4),vandq_u8(vshrq_n_u8(h,2),t))); } }
static inline void a16(const u8*q,float32x4_t s,float32x4_t k,float*w){ uint8x16_t v=vld1q_u8(q); uint16x8_t a=vmovl_u8(vget_low_u8(v)),b=vmovl_u8(vget_high_u8(v));
 vst1q_f32(w,vfmaq_f32(k,s,vcvtq_f32_u32(vmovl_u16(vget_low_u16(a))))); vst1q_f32(w+4,vfmaq_f32(k,s,vcvtq_f32_u32(vmovl_u16(vget_high_u16(a))))); vst1q_f32(w+8,vfmaq_f32(k,s,vcvtq_f32_u32(vmovl_u16(vget_low_u16(b))))); vst1q_f32(w+12,vfmaq_f32(k,s,vcvtq_f32_u32(vmovl_u16(vget_high_u16(b))))); }
static inline float dot256(const float*a,const float*b){ float32x4_t s[8]; for(int k=0;k<8;k++)s[k]=vdupq_n_f32(0); for(int i=0;i<256;i+=32)for(int k=0;k<8;k++)s[k]=vfmaq_f32(s[k],vld1q_f32(a+i+4*k),vld1q_f32(b+i+4*k)); for(int k=0;k<4;k++)s[k]=vaddq_f32(s[k],s[k+4]); return vaddvq_f32(vaddq_f32(vaddq_f32(s[0],s[1]),vaddq_f32(s[2],s[3]))); }
static inline int32_t sd(const u8*q,const int8_t*x,int n){ int32x4_t s=vdupq_n_s32(0); for(int i=0;i<n;i+=16)s=vdotq_s32(s,vreinterpretq_s8_u8(vld1q_u8(q+i)),vld1q_s8(x+i)); return vaddvq_s32(s); }
// bits: 4, 5, 6 fijos sin tabla; 0 = mezcla con tabla off[r] (bit 0 = Q6_K; los desplazamientos son pares)
typedef struct { const u8*d; const uint32_t*off; int bits,n,V; const float*x; const int8_t*xi; const float*sx; const int32_t*bs; float*out; atomic_int sig; } T;
static inline const u8* fila(T*t,int r,int*b){ if(t->bits){ *b=t->bits; return t->d+(size_t)r*NB*TB[t->bits]; } uint32_t o=t->off[r]; *b=o&1?6:4; return t->d+(o&~1u); }
void f32(T*t){ int a; while((a=atomic_fetch_add(&t->sig,256))<t->V) for(int r=a;r<a+256&&r<t->V;r++){ int b; const u8*p=fila(t,r,&b); float acc[16]={0}; u8 q[256]; float w[256],ls[8],lm[8];
  for(int k=0;k<NB;k++,p+=TB[b]){ if(k<NB-1)__builtin_prefetch(p+2*TB[b]);
   if(b==6){ cod6(p,q); float d=hf(p+208); for(int j=0;j<16;j++){ float s=d*(int8_t)p[192+j]; a16(q+16*j,vdupq_n_f32(s),vdupq_n_f32(-32*s),w+16*j);} }
   else { float d=hf(p),m=hf(p+2); esc(p+4,ls,lm); if(b==4)cod4(p+16,q); else cod5(p+16,p+48,q); for(int j=0;j<16;j++)a16(q+16*j,vdupq_n_f32(d*ls[j/2]),vdupq_n_f32(-m*lm[j/2]),w+16*j); }
   for(int i=0;i<t->n;i++)acc[i]+=dot256(w,t->x+i*N+256*k); }
  for(int i=0;i<t->n;i++)t->out[(size_t)i*t->V+r]=acc[i]; } }
void i8(T*t){ int a; while((a=atomic_fetch_add(&t->sig,256))<t->V) for(int r=a;r<a+256&&r<t->V;r++){ int b; const u8*p=fila(t,r,&b); float acc[16]={0}; u8 q[256]; float ls[8],lm[8];
  for(int k=0;k<NB;k++,p+=TB[b]){ if(k<NB-1)__builtin_prefetch(p+2*TB[b]);
   if(b==6){ cod6(p,q); float d=hf(p+208); for(int i=0;i<t->n;i++){ const int8_t*x=t->xi+i*N+256*k; const int32_t*B=t->bs+(i*NB+k)*16; int32_t S=0; for(int j=0;j<16;j++)S+=(int8_t)p[192+j]*(sd(q+16*j,x+16*j,16)-32*B[j]); acc[i]+=t->sx[i*NB+k]*d*S; } }
   else { float d=hf(p),m=hf(p+2); esc(p+4,ls,lm); if(b==4)cod4(p+16,q); else cod5(p+16,p+48,q);
    for(int i=0;i<t->n;i++){ const int8_t*x=t->xi+i*N+256*k; const int32_t*B=t->bs+(i*NB+k)*16; int32_t S=0,M=0; for(int j=0;j<8;j++){ S+=(int32_t)ls[j]*sd(q+32*j,x+32*j,32); M+=(int32_t)lm[j]*(B[2*j]+B[2*j+1]); } acc[i]+=t->sx[i*NB+k]*(d*S-m*M); } } }
  for(int i=0;i<t->n;i++)t->out[(size_t)i*t->V+r]=acc[i]; } }
void redondea(const float*x,int n,int8_t*xi,float*sx,int32_t*bs){ for(int k=0;k<n*NB;k++){ const float*v=x+256*k; float m=0; for(int i=0;i<256;i++){ float a=v[i]<0?-v[i]:v[i]; if(a>m)m=a; } float s=m/127,z=m>0?127/m:0; sx[k]=s; for(int j=0;j<16;j++){ int32_t S=0; for(int i=0;i<16;i++){ int32_t c=(int32_t)__builtin_rintf(v[16*j+i]*z); xi[256*k+16*j+i]=c; S+=c; } bs[16*k+j]=S; } } }
