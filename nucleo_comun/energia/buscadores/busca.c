// Busqueda de los k vecinos. Todos los metodos comparten disposicion por listas contiguas.
#include <arm_neon.h>
#include <Accelerate/Accelerate.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
#include <libproc.h>
#include <unistd.h>
#include <sys/resource.h>
typedef struct {float d;int i;} Par;
void uso(double*o){struct rusage_info_v6 r;proc_pid_rusage(getpid(),RUSAGE_INFO_V6,(rusage_info_t*)&r);
 o[0]=r.ri_energy_nj*1e-9;o[1]=(double)r.ri_instructions;o[2]=(double)r.ri_cycles;}
static inline void mete(Par*h,int k,float d,int i){ // monticulo de maximos, h[0] el peor
 if(d>=h[0].d)return;int p=0;for(;;){int c=2*p+1;if(c>=k)break;if(c+1<k&&h[c+1].d>h[c].d)c++;if(h[c].d<=d)break;h[p]=h[c];p=c;}h[p].d=d;h[p].i=i;}
static inline float l2(const float*a,const float*b,int n){float32x4_t s0=vdupq_n_f32(0),s1=s0,s2=s0,s3=s0;
 for(int j=0;j<n;j+=16){float32x4_t x0=vsubq_f32(vld1q_f32(a+j),vld1q_f32(b+j)),x1=vsubq_f32(vld1q_f32(a+j+4),vld1q_f32(b+j+4)),
 x2=vsubq_f32(vld1q_f32(a+j+8),vld1q_f32(b+j+8)),x3=vsubq_f32(vld1q_f32(a+j+12),vld1q_f32(b+j+12));
 s0=vfmaq_f32(s0,x0,x0);s1=vfmaq_f32(s1,x1,x1);s2=vfmaq_f32(s2,x2,x2);s3=vfmaq_f32(s3,x3,x3);}
 return vaddvq_f32(vaddq_f32(vaddq_f32(s0,s1),vaddq_f32(s2,s3)));}
static inline uint32_t l2i(const int8_t*a,const int8_t*b,int n){uint32x4_t s=vdupq_n_u32(0);
 for(int j=0;j<n;j+=16){uint8x16_t x=vreinterpretq_u8_s8(vabdq_s8(vld1q_s8(a+j),vld1q_s8(b+j)));s=vdotq_u32(s,x,x);}return vaddvq_u32(s);}
static void limpia(Par*h,int k){for(int i=0;i<k;i++){h[i].d=FLT_MAX;h[i].i=-1;}}
// lis: listas a visitar por consulta (nq x np); ini: comienzos de lista. salida: posiciones; lect: vectores leidos enteros (o coordenadas)
#define PARA_LISTAS for(int l=0;l<np;l++){int a=ini[lis[q*np+l]],b=ini[lis[q*np+l]+1];for(int i=a;i<b;i++)
void plano(const float*X,int D,const float*Q,int nq,const int*lis,int np,const int*ini,int k,Par*out,double*lect){double c=0;
 for(int q=0;q<nq;q++){Par*h=out+q*k;limpia(h,k);PARA_LISTAS{mete(h,k,l2(X+(size_t)i*D,Q+q*D,D),i);}c+=b-a;}}*lect=c;}
void abandono(const float*X,int D,const float*Q,int nq,const int*lis,int np,const int*ini,int k,Par*out,double*lect){double c=0;
 for(int q=0;q<nq;q++){Par*h=out+q*k;limpia(h,k);PARA_LISTAS{const float*x=X+(size_t)i*D,*y=Q+q*D;float s=0;int j=0;
  for(;j<D;){int m=j+32>D?D-j:32;s+=l2(x+j,y+j,m);j+=m;if(s>=h[0].d)break;}c+=(double)j/D;if(j==D)mete(h,k,s,i);}}}*lect=c;}
void lotes(const float*X,const float*nx,int n,int D,const float*Q,int nq,int k,Par*out){static float G[64*1024];
 for(int q=0;q<nq;q+=64){int m=nq-q<64?nq-q:64;float nn[64];for(int u=0;u<m;u++){nn[u]=0;for(int j=0;j<D;j++)nn[u]+=Q[(q+u)*D+j]*Q[(q+u)*D+j];limpia(out+(q+u)*k,k);}
  for(int a=0;a<n;a+=1024){int b=n-a<1024?n-a:1024;cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,m,b,D,-2,Q+q*D,D,X+(size_t)a*D,D,0,G,1024);
   for(int u=0;u<m;u++){Par*h=out+(q+u)*k;float*g=G+u*1024;for(int i=0;i<b;i++){float d=g[i]+nx[a+i]+nn[u];if(d<h[0].d)mete(h,k,d,a+i);}}}}}
// codigos de 8 bits (dc coordenadas) + repaso fijo de R; t2 = norma^2 del resto (o NULL)
void repaso(const float*X,int D,const float*Q,const int8_t*C,int dc,float s2,const float*rt,const int8_t*QC,const float*qrt,int R,
 int nq,const int*lis,int np,const int*ini,int k,Par*out,double*lect){double c=0;Par*H=malloc(sizeof(Par)*R);
 for(int q=0;q<nq;q++){limpia(H,R);const int8_t*y=QC+q*dc;PARA_LISTAS{float d=s2*l2i(C+(size_t)i*dc,y,dc);if(rt)d+=rt[i]*rt[i]+qrt[q]*qrt[q];mete(H,R,d,i);}}
  Par*h=out+q*k;limpia(h,k);for(int r=0;r<R;r++)if(H[r].i>=0){mete(h,k,l2(X+(size_t)H[r].i*D,Q+q*D,D),H[r].i);c++;}}free(H);*lect=c;}
// CERT: cota LB = max(0, s*|ci-cq| - ei - eq)^2 + (ri-rq)^2 ; nunca descarta un vecino
void cert(const float*X,int D,const float*Q,const int8_t*C,int dc,float s,const float*e,const float*rt,const int8_t*QC,const float*qe,const float*qrt,int n,
 int nq,const int*lis,int np,const int*ini,int k,Par*out,double*lect){double c=0;float*L=malloc(sizeof(float)*(n+4));uint32_t*I=malloc(4*(n+4));int R=2*k;Par H[256];
 for(int q=0;q<nq;q++){limpia(H,R);const int8_t*y=QC+q*dc;
  PARA_LISTAS I[i]=l2i(C+(size_t)i*dc,y,dc);
   int i=a;float32x4_t vq=vdupq_n_f32(qe[q]),vr=vdupq_n_f32(qrt[q]),z=vdupq_n_f32(0);
   for(;i+4<=b;i+=4){float32x4_t h=vmulq_n_f32(vsqrtq_f32(vcvtq_f32_u32(vld1q_u32(I+i))),s);h=vmaxq_f32(z,vsubq_f32(vsubq_f32(h,vld1q_f32(e+i)),vq));
    float32x4_t t=vsubq_f32(vld1q_f32(rt+i),vr);vst1q_f32(L+i,vfmaq_f32(vmulq_f32(h,h),t,t));}
   for(;i<b;i++){float h=s*sqrtf((float)I[i])-e[i]-qe[q];if(h<0)h=0;float t=rt[i]-qrt[q];L[i]=h*h+t*t;}
   for(i=a;i<b;i++)if(L[i]<H[0].d)mete(H,R,L[i],i);}
  Par*h=out+q*k;limpia(h,k);for(int r=0;r<R;r++)if(H[r].i>=0){mete(h,k,l2(X+(size_t)H[r].i*D,Q+q*D,D),H[r].i);L[H[r].i]=FLT_MAX;c++;}
  // holgura relativa para el redondeo
  PARA_LISTAS if(L[i]*0.9999f<h[0].d){mete(h,k,l2(X+(size_t)i*D,Q+q*D,D),i);c++;}}
 }free(L);free(I);*lect=c;}
