// Idea: nuestro grupo (escala FP16 + 128 codigos de K bits) y nuestra compensacion arrastrada por camino, pero con la rejilla de ventana de 16 bits (2^(16-K) estados) y el libro mcg. Estado inicial 0. Mismos bytes.
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
extern "C" void amplia(const float*t,float*rec,int m,int K,const float*U,const float*D,const float*T,int refine,float ini){
 const int S=65536>>K,Q=1<<K,Kr=16-K;std::vector<float>F(2L*S*128),d(S),nd(S),ne(S);std::vector<uint16_t>pr(128L*S);
 for(int g=0;g<m;g++){const float*a=t+128*g;float ss=0;for(int i=0;i<128;i++)ss+=a[i]*a[i];float sc=(float)(_Float16)(sqrtf(ss/128)*ini),bs=sc,be=INFINITY;float r[128],br[128]={0};
  for(int it=0;it<=refine;it++){std::fill(d.begin(),d.end(),INFINITY);d[0]=0;float*cur=&F[0],*nx=&F[(long)S*128];memset(cur,0,4L*S*128);
   for(int i=0;i<128;i++){uint16_t*p=&pr[(long)i*S];float Di=D[i];
    for(int h=0;h<(S>>K);h++){float bc[256],bq[256];int bk[256];for(int c=0;c<Q;c++){bc[c]=INFINITY;bk[c]=0;bq[c]=0;}
     for(int k=0;k<Q;k++){int s=(k<<(Kr-K))|h;if(d[s]==INFINITY)continue;float z0=a[i]+cur[128L*s+i],ds=d[s];const float*L=T+((long)s<<K);
      for(int c=0;c<Q;c++){float z=z0-sc*L[c],q=ds+Di*z*z;bool w=q<bc[c];bc[c]=w?q:bc[c];bk[c]=w?s:bk[c];bq[c]=w?a[i]-sc*L[c]:bq[c];}}
     for(int c=0;c<Q;c++){int n=(h<<K)|c;nd[n]=bc[c];p[n]=bk[c];ne[n]=bq[c];}}
    const float*u=U+128*i;for(int s=0;s<S;s++){if(nd[s]==INFINITY)continue;const float*o=cur+128L*p[s];float*n=nx+128L*s,e=ne[s];for(int k=i+1;k<128;k++)n[k]=o[k]+e*u[k];}
    std::swap(cur,nx);std::swap(d,nd);}
   int st=std::min_element(d.begin(),d.end())-d.begin();for(int i=127;i>=0;i--){int p=pr[(long)i*S+st];r[i]=T[((long)p<<K)|(st&(Q-1))];st=p;}
   float ta[128]={0},ra[128]={0};for(int j=0;j<128;j++){const float*u=U+128*j;ta[j]+=a[j];ra[j]+=r[j];for(int k=j+1;k<128;k++){ta[k]+=a[j]*u[k];ra[k]+=r[j]*u[k];}}
   float dot=0,rr=0,er=0;for(int i=0;i<128;i++){dot+=D[i]*ta[i]*ra[i];rr+=D[i]*ra[i]*ra[i];float z=ta[i]-sc*ra[i];er+=D[i]*z*z;}
   if(er<be){be=er;bs=sc;memcpy(br,r,512);}float nn=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(nn==sc)break;sc=nn;}
  for(int i=0;i<128;i++)rec[128L*g+i]=bs*br[i];}}
