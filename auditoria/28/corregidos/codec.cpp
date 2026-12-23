#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <limits>
void had(float *a){for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
static const int coset[4][2]={{0,2},{3,1},{2,0},{1,3}};
extern "C" void encode22(const float*x,float*y,int n,int b,const float*sign,const float*lut,unsigned char*bytes,int refine,int rotate){
 int stride=16*b+2,levels=2<<b;
 #pragma omp parallel for schedule(static)
 for(int g=0;g<n/128;g++){
  float a[128],r[128]; unsigned char best[128],codes[128];float ss=0;
  for(int i=0;i<128;i++){a[i]=x[128*g+i]*(rotate?sign[i]:1);ss+=a[i]*a[i];}
  if(rotate)had(a); else ss/=128.f;
  float scale=(float)(_Float16)sqrtf(ss);float bestscale=scale,besterr=INFINITY;
  for(int it=0;it<=refine;it++){
   if(!(scale>0))scale=0;if(scale>65504.f)scale=65504.f;
   float d[4]={0,INFINITY,INFINITY,INFINITY};unsigned char pred[128][4],code[128][4];
   for(int i=0;i<128;i++){
    float nd[4]={INFINITY,INFINITY,INFINITY,INFINITY};float e[4];int near[4];
    for(int k=0;k<4;k++){e[k]=INFINITY;near[k]=k;for(int j=k;j<levels;j+=4){float z=a[i]-scale*lut[j];float q=z*z;if(q<e[k]){e[k]=q;near[k]=j;}}}
    for(int p=0;p<4;p++)for(int v=0;v<2;v++){int k=coset[p][v],s=(p&1)*2+v;float cost=d[p]+e[k];if(cost<nd[s]){nd[s]=cost;pred[i][s]=p;code[i][s]=near[k];}}
    std::copy(nd,nd+4,d);
   }
   int st=std::min_element(d,d+4)-d;float dot=0,rr=0,err=0;
   for(int i=127;i>=0;i--){int j=code[i][st];codes[i]=(j/4)*2+(st&1);r[i]=lut[j];dot+=a[i]*r[i];rr+=r[i]*r[i];float z=a[i]-scale*r[i];err+=z*z;st=pred[i][st];}
   if(err<besterr){besterr=err;bestscale=scale;std::memcpy(best,codes,128);}
   float next=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(next==scale)break;scale=next;
  }
  auto*o=bytes+g*stride;_Float16 sh=(_Float16)bestscale;std::memcpy(o,&sh,2);std::memset(o+2,0,stride-2);int p=0;
  for(int i=0;i<128;i++){int c=best[i],v=c&1,j=(c/2)*4+coset[p][v];r[i]=lut[j]*bestscale;p=(p&1)*2+v;int off=i*b;unsigned word=(unsigned)c<<(off%8);o[2+off/8]|=word&255;if(off%8+b>8)o[3+off/8]|=word>>8;}
  if(rotate)had(r);for(int i=0;i<128;i++)y[g*128+i]=r[i]*(rotate?sign[i]/128.f:1.f);
 }
}
extern "C" void scalar22(const float*x,float*y,int n,int b,unsigned char*bytes,int refine){
 int L=1<<b,stride=16*b+2;
 #pragma omp parallel for schedule(static)
 for(int g=0;g<n/128;g++){
  const float*a=x+g*128;float mx=0;for(int i=0;i<128;i++)mx=std::max(mx,std::abs(a[i]));float scale=(float)(_Float16)(mx/(L-1)*2);float besterr=INFINITY,bs=scale;unsigned char best[128],q[128];
  for(int it=0;it<=refine;it++){float dot=0,rr=0,err=0;for(int i=0;i<128;i++){int c=scale>0?std::clamp(int(std::nearbyint(a[i]/scale+(L-1)*.5f)),0,L-1):L/2;float r=c-(L-1)*.5f,z=a[i]-scale*r;q[i]=c;dot+=a[i]*r;rr+=r*r;err+=z*z;}if(err<besterr){besterr=err;bs=scale;std::memcpy(best,q,128);}float next=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(next==scale)break;scale=next;}
  auto*o=bytes+g*stride;_Float16 sh=(_Float16)bs;std::memcpy(o,&sh,2);std::memset(o+2,0,stride-2);for(int i=0;i<128;i++){unsigned c=best[i],off=i*b,w=c<<(off%8);o[2+off/8]|=w&255;if(off%8+b>8)o[3+off/8]|=w>>8;y[g*128+i]=(c-(L-1)*.5f)*bs;}
 }
}
