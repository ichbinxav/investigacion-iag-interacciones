#include <cmath>
#include <cstdint>
#include <algorithm>
#include <cstring>
using namespace std;
void had(float *a){
 for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s){
#pragma omp simd
 for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
}
template<int K> void trellis(float *x,float*y,int n,float*sign,float*lut,unsigned char*bytes,int refine){
 constexpr int S=1<<K;
 unsigned int nearest[8193];
 for(int i=0;i<=8192;i++){
  float z=(i-4096)/512.f;unsigned u=0;
  for(int r=0;r<4;r++){
   int j=r;while(j+4<2*S && z>(lut[j]+lut[j+4])*.5f)j+=4;
   u|=j<<(8*r);
  }nearest[i]=u;
 }
#pragma omp parallel for num_threads(6)
 for(int g=0;g<n/128;g++){
 alignas(64) float a[128];float ss=0;
 for(int i=0;i<128;i++){float v=x[g*128+i];ss+=v*v;a[i]=v*sign[i];}
 had(a);_Float16 scale=(_Float16)sqrtf(ss);
 float inv=scale>0?1.f/scale:0;
 unsigned char back[128][4];float d0=0,d1=1e20f,d2=1e20f,d3=1e20f;
 for(int i=0;i<128;i++){
 float z=a[i]*inv;unsigned u=nearest[clamp(int(nearbyintf(z*512))+4096,0,8192)];
 int j0=u&255,j1=(u>>8)&255,j2=(u>>16)&255,j3=u>>24;
 float a0=z-lut[j0],a1=z-lut[j1],a2=z-lut[j2],a3=z-lut[j3];
 float v0=a0*a0,v1=a1*a1,v2=a2*a2,v3=a3*a3;
 float b0=d0+v0,b1=d2+v2,c0=d0+v2,c1=d2+v0;
 float e0=d1+v3,e1=d3+v1,f0=d1+v1,f1=d3+v3;
 back[i][0]=b0<=b1?j0:j2+32;back[i][1]=c0<=c1?j2:j0+32;
 back[i][2]=e0<=e1?j3:j1+32;back[i][3]=f0<=f1?j1:j3+32;
 d0=min(b0,b1);d1=min(c0,c1);d2=min(e0,e1);d3=min(f0,f1);
 }
 float ds[]={d0,d1,d2,d3};int st=min_element(ds,ds+4)-ds;
 unsigned char*o=bytes+g*(K*16+2);unsigned tmp=0;int shift=0;float dot=0,rr=0;
 for(int i=127;i>=0;i--){
 int c=back[i][st],j=c&31;float q=lut[j];dot+=a[i]*q;rr+=q*q;a[i]=q;
 tmp|=((j/4)*2+(st&1))<<shift;shift+=K;
 if(shift>=8){o[2+(i*K+7)/8]=tmp&255;tmp>>=8;shift-=8;}
 st=(st>>1)+2*(c>>5);
 }
 if(refine==1)scale=(_Float16)(dot/max(rr,1e-20f));
 if(refine==2)scale=(_Float16)(sqrtf(ss*128/max(rr,1e-20f)));
 memcpy(o,&scale,2);had(a);for(int i=0;i<128;i++)y[g*128+i]=a[i]*sign[i]*float(scale)/128.f;
 }}
extern "C" void tc(float*x,float*y,int n,int k,float*s,float*l,unsigned char*o,int r){
if(k==3)trellis<3>(x,y,n,s,l,o,r);else trellis<4>(x,y,n,s,l,o,r);}
