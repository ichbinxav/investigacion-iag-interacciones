#include <cmath>
#include <cstdint>
#include <algorithm>
using namespace std;
void had(float *a){
 for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s){
#pragma omp simd
 for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
}
template<int K> void trellis(float *x,float*y,int n,float*sign,float*lut,unsigned char*bytes){
 constexpr int S=1<<K;
#pragma omp parallel for num_threads(7)
 for(int g=0;g<n/128;g++){
 alignas(64) float a[128];float ss=0;
 for(int i=0;i<128;i++){float v=x[g*128+i];ss+=v*v;a[i]=v*sign[i];}
 had(a);_Float16 scale=sqrtf(ss)+1e-12f;
 float inv=scale>0?1.f/scale:0;
 unsigned char back[128][2];float d0=0,d1=1e20f;
 for(int i=0;i<128;i++){
 float z=a[i]*inv;
 int t=clamp(int(floorf(z*(K==3?3.15f:5.7f)+S)),0,2*S-1);
 // LUT assignment by sorted reconstruction level, nearest in each of four cosets
 float v[4];int id[4];
 for(int r=0;r<4;r++){
 int j=clamp(((t-r+2+4)>>2)-1,0,S/2-1)*4+r;
 float diff=z-lut[j];v[r]=diff*diff;id[r]=j;
 }
 float b0=d0+v[0],b1=d1+v[2],c0=d0+v[3],c1=d1+v[1];
 back[i][0]=b0<=b1?id[0]:id[2];back[i][1]=c0<=c1?id[3]:id[1];
 d0=min(b0,b1);d1=min(c0,c1);
 }
 int st=d1<d0;unsigned char*o=bytes+g*(K*16+2);
 __builtin_memcpy(o,&scale,2);o+=2;
 unsigned tmp=0;int shift=0;
 for(int i=127;i>=0;i--){
 int j=back[i][st];a[i]=lut[j]*float(scale)/128.f;
 tmp|=((j/4)*2+st)<<shift;shift+=K;
 if(shift>=8){o[(i*K+7)/8]=tmp&255;tmp>>=8;shift-=8;}
 st=(j%4==1||j%4==2);
 }
 had(a);for(int i=0;i<128;i++)y[g*128+i]=a[i]*sign[i];
 }}
extern "C" void tc(float*x,float*y,int n,int k,float*s,float*l,unsigned char*o){
if(k==3)trellis<3>(x,y,n,s,l,o);else trellis<4>(x,y,n,s,l,o);}
