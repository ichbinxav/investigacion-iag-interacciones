// Vecino mas cercano exacto con tabla cambiante. d=64, uint8.
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <time.h>
#define D 64
typedef uint8_t u8;
typedef struct{int n; int tau; int d[33]; int id[33];} L; // toda fila fuera de la lista esta a distancia >= tau
static inline int blq(const u8*a,const u8*b,int n){int s=0;for(int i=0;i<n;i++){int e=(int)a[i]-(int)b[i];s+=e*e;}return s;}
// devuelve distancia, o un valor >= t si para antes; *k = terminos
#define EA(B) static inline int ea##B(const u8*a,const u8*b,int t,int*k){int s=0,i=0;for(;i<D;){s+=blq(a+i,b+i,B);i+=B;if(s>=t)break;}*k=i;return s;}
EA(4) EA(8) EA(16) EA(32) EA(64)
static inline void mete(L*l,int m,int d,int id){ // d < tau
  int i=l->n; while(i>0&&l->d[i-1]>d){l->d[i]=l->d[i-1];l->id[i]=l->id[i-1];i--;}
  l->d[i]=d;l->id[i]=id; if(l->n<m)l->n++; else l->tau=l->d[m]; }
// c: [terminos, comparaciones y apuntes, reescaneos]
#define PASA(B) static inline void pasa##B(const u8*q,const u8*x,int id,L*l,int m,int64_t*c,int cuenta){int k;int d=ea##B(q,x,l->tau,&k);\
  if(cuenta){c[0]+=k;c[1]+=k/B;} if(d<l->tau){ if(cuenta)c[1]+=m; mete(l,m,d,id);} }
PASA(4) PASA(8) PASA(16) PASA(32) PASA(64)
#define RONDA(B) static void ronda##B(const u8*T,int N,const u8*Q,int nq,L*S,int m,const int*ch,int r,const u8*sucia,const u8*nueva,int inc,int64_t*c,int cuenta){\
 for(int q=0;q<nq;q++){L*l=S+q;const u8*Y=Q+q*D;int todo=!inc||nueva[q];\
  if(!todo){int j=0;for(int i=0;i<l->n;i++)if(!sucia[l->id[i]]){l->d[j]=l->d[i];l->id[j]=l->id[i];j++;} l->n=j; if(cuenta)c[1]+=m;\
    for(int i=0;i<r;i++)pasa##B(Y,T+(size_t)ch[i]*D,ch[i],l,m,c,cuenta); if(l->n==0)todo=1;}\
  if(todo){if(cuenta)c[2]++;l->n=0;l->tau=1<<30;for(int i=0;i<N;i++)pasa##B(Y,T+(size_t)i*D,i,l,m,c,cuenta);} } }
RONDA(4) RONDA(8) RONDA(16) RONDA(32) RONDA(64)
static double seg(){struct timespec t;clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);return t.tv_sec+1e-9*t.tv_nsec;}
// T0: tabla inicial. cambios: R x r filas y sus valores nuevos. qidx: R+1 x nq consultas ya montadas (R+1,nq,D); nueva: R x nq
// aviso=0: hay que descubrir los cambios comparando con una copia.
double corre(const u8*T0,int N,const u8*QQ,int nq,int R,int r,const int*ch,const u8*val,const u8*nueva,int inc,int m,int B,int aviso,int cuenta,int64_t*c,int*res){
  u8*T=malloc((size_t)N*D),*C=malloc((size_t)N*D),*su=calloc(N,1);int*ch2=malloc(sizeof(int)*N);L*S=calloc(nq,sizeof(L));
  memcpy(T,T0,(size_t)N*D);memcpy(C,T0,(size_t)N*D);c[0]=c[1]=c[2]=0;double tt=0;int64_t z[3]={0,0,0};
  if(inc)ronda16(T,N,QQ,nq,S,m,0,0,su,su,0,z,0); // estado inicial, fuera del cronometro e igual para todos
  for(int e=0;e<R;e++){
    for(int i=0;i<r;i++)memcpy(T+(size_t)ch[e*r+i]*D,val+((size_t)e*r+i)*D,D);
    const int*h=ch+e*r;int rr=r;double t=seg();
    if(inc){ if(!aviso){rr=0;for(int i=0;i<N;i++)if(memcmp(T+(size_t)i*D,C+(size_t)i*D,D)){ch2[rr++]=i;memcpy(C+(size_t)i*D,T+(size_t)i*D,D);}h=ch2;if(cuenta)c[1]+=(int64_t)N*D;}
      for(int i=0;i<rr;i++)su[h[i]]=1; }
    const u8*Q=QQ+(size_t)(e+1)*nq*D,*nv=nueva+(size_t)e*nq;
    switch(B){case 4:ronda4(T,N,Q,nq,S,m,h,rr,su,nv,inc,c,cuenta);break;case 8:ronda8(T,N,Q,nq,S,m,h,rr,su,nv,inc,c,cuenta);break;
     case 16:ronda16(T,N,Q,nq,S,m,h,rr,su,nv,inc,c,cuenta);break;case 32:ronda32(T,N,Q,nq,S,m,h,rr,su,nv,inc,c,cuenta);break;
     default:ronda64(T,N,Q,nq,S,m,h,rr,su,nv,inc,c,cuenta);}
    if(inc)for(int i=0;i<rr;i++)su[h[i]]=0;
    tt+=seg()-t; for(int q=0;q<nq;q++)res[e*nq+q]=S[q].d[0];
  }
  free(T);free(C);free(su);free(ch2);free(S);return tt;}
