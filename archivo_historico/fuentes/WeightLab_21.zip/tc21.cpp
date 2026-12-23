#include <cmath>
#include <cstdint>
#include <algorithm>
#include <cstring>
using namespace std;
static void had(float *a){
 for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}
}
template<int K> static float fit(const float*a,float scale,const float*lut,unsigned char*path){
 constexpr int S=1<<K; constexpr float D=K==3?3.15f:5.7f;
 unsigned char back[128][2];float d0=0,d1=1e20f;
 for(int i=0;i<128;i++){
  float z=a[i]/scale;float t=z*D+S-.5f;
  float v[4];int id[4];
  for(int r=0;r<4;r++){int j=clamp(int(floorf((t-r+2.f)/4.f)),0,S/2-1)*4+r;float dif=z-lut[j];v[r]=dif*dif;id[r]=j;}
  float b0=d0+v[0],b1=d1+v[2],c0=d0+v[3],c1=d1+v[1];
  back[i][0]=b0<=b1?id[0]:id[2];back[i][1]=c0<=c1?id[3]:id[1];d0=min(b0,b1);d1=min(c0,c1);
 }
 int st=d1<d0;float err=0;
 for(int i=127;i>=0;i--){int j=back[i][st];path[i]=j;float e=a[i]-lut[j]*scale;err+=e*e;st=(j%4==1||j%4==2);}
 return err;
}
template<int K> static void trellis(float*x,float*y,int n,float*sign,float*lut,unsigned char*bytes){
 #pragma omp parallel for num_threads(7)
 for(int g=0;g<n/128;g++){
  alignas(64) float a[128];float ss=0;
  for(int i=0;i<128;i++){float v=x[g*128+i];ss+=v*v;a[i]=v*sign[i];}
  had(a);_Float16 scale=max(sqrtf(ss),1e-7f);
  unsigned char path[128],candidate[128];float best=fit<K>(a,float(scale),lut,path);
  for(int iter=0;iter<4;iter++){
   float dot=0,den=0;for(int i=0;i<128;i++){float q=lut[path[i]];dot+=a[i]*q;den+=q*q;}
   _Float16 next=max(dot/max(den,1e-20f),1e-7f);
   float e=fit<K>(a,float(next),lut,candidate);
   if(e<best){best=e;scale=next;memcpy(path,candidate,128);}else break;
  }
  unsigned char*o=bytes+g*(K*16+2);memcpy(o,&scale,2);o+=2;
  unsigned tmp=0;int shift=0;
  for(int i=127;i>=0;i--){int j=path[i];int st=(j%4==1||j%4==3);a[i]=lut[j]*float(scale)/128.f;
   tmp|=((j/4)*2+st)<<shift;shift+=K;if(shift>=8){o[(i*K+7)/8]=tmp&255;tmp>>=8;shift-=8;}
  }
  had(a);for(int i=0;i<128;i++)y[g*128+i]=a[i]*sign[i];
 }
}
extern "C" void tc(float*x,float*y,int n,int k,float*s,float*l,unsigned char*o){if(k==3)trellis<3>(x,y,n,s,l,o);else trellis<4>(x,y,n,s,l,o);}
