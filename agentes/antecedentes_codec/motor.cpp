// Viterbi general para rejillas de desplazamiento con error arrastrado por cada camino.
// estado: v bits; en cada paso entra c (b bits) y pasan r bits: est' = ((est<<r)|(c&(2^r-1)))&(2^v-1); valor = esc*T[(est<<b)|c].
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
#include <thread>
typedef std::vector<float> V;
struct M{int n,b,v,r;const float*U,*D,*T;bool fb;V F;std::vector<uint16_t>pr,co;V d,nd,ne;std::vector<uint16_t> _;
 M(int n,int b,int v,int r,const float*U,const float*D,const float*T,bool fb):n(n),b(b),v(v),r(r),U(U),D(D),T(T),fb(fb){size_t S=1u<<v;pr.resize(n*S);co.resize(n*S);d.resize(S);nd.resize(S);ne.resize(S);if(fb)F.resize(2*S*n);}
 // ini/fin: estado obligatorio o -1. Devuelve coste; c: codigos; est: estados antes de cada paso (n+1)
 float corre(const float*a,float s,int ini,int fin,uint16_t*c,int*est){const int S=1<<v,mk=S-1,C=1<<b,R=1<<r;const float INF=INFINITY;float*cur=F.data(),*nx=cur+(fb?(size_t)S*n:0);
  if(ini<0)std::fill(d.begin(),d.end(),0.f);else{std::fill(d.begin(),d.end(),INF);d[ini]=0;}
  if(fb)std::memset(F.data(),0,sizeof(float)*S*n);
  V sT;for(int i=0;i<n;i++){std::fill(nd.begin(),nd.end(),INF);uint16_t*pi=&pr[(size_t)i*S],*ci=&co[(size_t)i*S];float Di=D[i];
   if(r==b&&(b==3||b==4)){const int J=1<<b,Q=S>>b;static thread_local V dx,zx;static thread_local std::vector<int>bj;dx.resize(S);zx.resize(S);bj.assign(S,0);  // atajo vectorizable: arista j*S+t
    float*__restrict dp_=dx.data(),*__restrict zp_=zx.data();for(int j=0;j<J;j++){auto rell=[&](auto K){for(int q=0;q<Q;q++){int p=j*Q+q;const float z0=a[i]+(fb?cur[(size_t)p*n+i]:0.f),d0=d[p];for(int u=0;u<K.value;u++)dp_[q*K.value+u]=d0;for(int u=0;u<K.value;u++)zp_[q*K.value+u]=z0;}};if(b==3)rell(std::integral_constant<int,8>{});else rell(std::integral_constant<int,16>{});
     const float*__restrict L=T+(size_t)j*S;float*__restrict N=nd.data(),*__restrict E=ne.data();int*__restrict B=bj.data();const float*__restrict X=dx.data(),*__restrict Y=zx.data();const float ai=a[i];
     _Pragma("clang loop vectorize(assume_safety) interleave(enable)")
     for(int t=0;t<S;t++){float z=Y[t]-s*L[t],w=X[t]+Di*z*z;bool g=w<N[t];N[t]=g?w:N[t];E[t]=g?z-(Y[t]-ai):E[t];B[t]=g?j:B[t];}}
    for(int t=0;t<S;t++){pi[t]=bj[t]*Q+(t>>b);ci[t]=t&(C-1);}}
   else for(int p=0;p<S;p++){float dp=d[p];if(dp==INF)continue;float z0=a[i]+(fb?cur[(size_t)p*n+i]:0.f);const float*L=T+((size_t)p<<b);
    for(int u=0;u<R;u++){float bq=INF;int bc=u;for(int k=u;k<C;k+=R){float z=z0-s*L[k],q=z*z;if(q<bq){bq=q;bc=k;}}
     int t=((p<<r)|u)&mk;float w=dp+Di*bq;if(w<nd[t]){nd[t]=w;pi[t]=p;ci[t]=bc;ne[t]=a[i]-s*L[bc];}}}
   if(fb){const float*u=U+(size_t)n*i;for(int t=0;t<S;t++){if(nd[t]==INF)continue;const float*o=cur+(size_t)n*pi[t];float*w=nx+(size_t)n*t,e=ne[t];for(int k=i+1;k<n;k++)w[k]=o[k]+e*u[k];}std::swap(cur,nx);}
   std::swap(d,nd);}
  int st=fin>=0?fin:int(std::min_element(d.begin(),d.end())-d.begin());float J=d[st];est[n]=st;
  for(int i=n-1;i>=0;i--){c[i]=co[(size_t)i*S+st];st=pr[(size_t)i*S+st];est[i]=st;}return J;}
};
static float f16(float x){return (float)(_Float16)x;}
// modo 0: escala dada (esc). 1: FP16 libre con refino (como comps). 2: rejilla logaritmica: base*2^(paso*k), k en [-K,K), con refino.
// ini: estado inicial de cada fila (se actualiza con el final). cola: 1 = circular en dos pasadas (sin error arrastrado hacia el arranque).
extern "C" void codifica(const float*t,float*rec,uint16_t*cod,float*esc,int*ini,int m,int n,int b,int v,int r,const float*U,const float*D,const float*T,int fb,int modo,int refino,float paso,int K,int cola,int hilos,float*tara){
 auto f=[&](int h){M q(n,b,v,r,U,D,T,fb);std::vector<uint16_t>c(n),bc(n);std::vector<int>e(n+1);V rr(n),ta(n),ra(n),rot(n),br(n);
  for(int g=h;g<m;g+=hilos){const float*a=t+(size_t)n*g;
   if(cola==2){float s=esc[g];int w=n/2;V f(n);q.corre(a,s,-1,-1,c.data(),e.data());  // circular con error arrastrado: 1) libre; 2) girado con la compensacion ya fijada; 3) cerrado
    for(int i=0;i<n;i++)f[i]=a[i];if(fb)for(int j=0;j<n;j++){float z=a[j]-s*T[((size_t)e[j]<<b)|c[j]];const float*u=U+(size_t)n*j;for(int k=j+1;k<n;k++)f[k]+=z*u[k];}
    for(int i=0;i<n;i++)rot[i]=f[(i+w)%n];q.fb=false;V dg(n);const float*D0=q.D;for(int i=0;i<n;i++)dg[i]=D0[(i+w)%n];q.D=dg.data();q.corre(rot.data(),s,-1,-1,c.data(),e.data());int x=e[n-w];q.fb=fb;q.D=D0;q.corre(a,s,x,x,c.data(),e.data());ini[g]=x;
    for(int i=0;i<n;i++){rr[i]=T[((size_t)e[i]<<b)|c[i]];cod[(size_t)n*g+i]=c[i];rec[(size_t)n*g+i]=s*rr[i];ta[i]=ra[i]=0;}
    for(int j=0;j<n;j++){ta[j]+=a[j];ra[j]+=rr[j];const float*u=U+(size_t)n*j;for(int k=j+1;k<n;k++){ta[k]+=a[j]*u[k];ra[k]+=rr[j]*u[k];}}
    float dot=0,r2=0;for(int i=0;i<n;i++){dot+=D[i]*ta[i]*ra[i];r2+=D[i]*ra[i]*ra[i];}tara[2*g]=dot;tara[2*g+1]=r2;continue;}
   if(cola){float s=esc[g];int w=n/2;for(int i=0;i<n;i++)rot[i]=a[(i+w)%n];q.corre(rot.data(),s,-1,-1,c.data(),e.data());int x=e[n-w];q.corre(a,s,x,x,c.data(),e.data());
    for(int i=0;i<n;i++){cod[(size_t)n*g+i]=c[i];rec[(size_t)n*g+i]=s*T[((size_t)e[i]<<b)|c[i]];}ini[g]=x;continue;}
   float base=esc[g];auto Q=[&](float s){if(modo==1)return f16(s);if(modo==2){int k=(int)std::lround(std::log2(std::max(s,1e-20f)/base)/paso);k=std::clamp(k,-K,K-1);return base*std::exp2(paso*k);}return base;};
   float s=modo==1?0:base;if(modo==1){float ss=0;for(int i=0;i<n;i++)ss+=a[i]*a[i];s=f16(sqrtf(ss/n));}
   float bs=s,be=INFINITY;int bf=0;std::memset(ta.data(),0,4*n);
   for(int j=0;j<n;j++){ta[j]+=a[j];const float*u=U+(size_t)n*j;for(int k=j+1;k<n;k++)ta[k]+=a[j]*u[k];}
   for(int it=0;it<=refino;it++){q.corre(a,s,ini[g],-1,c.data(),e.data());for(int i=0;i<n;i++)rr[i]=T[((size_t)e[i]<<b)|c[i]];
    std::memset(ra.data(),0,4*n);for(int j=0;j<n;j++){ra[j]+=rr[j];const float*u=U+(size_t)n*j;for(int k=j+1;k<n;k++)ra[k]+=rr[j]*u[k];}
    float dot=0,r2=0,er=0;for(int i=0;i<n;i++){dot+=D[i]*ta[i]*ra[i];r2+=D[i]*ra[i]*ra[i];float z=ta[i]-s*ra[i];er+=D[i]*z*z;}
    tara[2*g]=dot;tara[2*g+1]=r2;
    if(er<be){be=er;bs=s;bc=c;br=rr;bf=e[n];}
    float nx=Q(std::max(0.f,dot/std::max(r2,1e-20f)));if(nx==s)break;s=nx;}
   esc[g]=bs;ini[g]=bf;for(int i=0;i<n;i++){cod[(size_t)n*g+i]=bc[i];rec[(size_t)n*g+i]=bs*br[i];}}};
 std::vector<std::thread>th;for(int h=0;h<hilos;h++)th.emplace_back(f,h);for(auto&x:th)x.join();}
// Codigo mcg de EXL3 v0.0.38 (transcrito en exl3_05B/ref_exl3.c)
extern "C" void tabla_mcg(float*T){for(uint32_t w=0;w<65536;w++){uint32_t x=w*0xCBAC1FEDu;x=(x&0x8fff8fffu)^0x3b603b60u;_Float16 h[2];std::memcpy(h,&x,4);T[w]=(float)(_Float16)((float)h[0]+(float)h[1]);}}
