#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
extern "C" void unpack(unsigned *q,_Float16 *s,float *x,int n,int d){
#pragma omp parallel for num_threads(3)
for(int i=0;i<n;i++){
#pragma omp simd
for(int j=0;j<d;j++)x[i*d+j]=(int((q[(i/8)*d+j]>>(4*(i%8)))&15)-8)*float(s[(i/128)*d+j]);
}}
template<int G,int K> void quant(float*x,float*y,int n,int adaptive){
#pragma omp parallel for num_threads(3)
for(int i=0;i<n;i+=G){
float m=0;
#pragma omp simd reduction(+:m)
for(int j=0;j<G;j++)m+=x[i+j]*x[i+j];
float a=sqrtf(m/G)*(K==4?1.0f:(K==8?.58f:.325f))+1e-10f;
float best=1e30f;
for(int p=0;p<=adaptive;p++){
float off=p?0:.5f,lo=-(K/2)+off,hi=lo+(K-1);
float dot=0,ss=0,inv=1/a;
alignas(64) float r[G];
#pragma omp simd reduction(+:dot,ss)
for(int j=0;j<G;j++){
float v=x[i+j],u=min(hi,max(lo,nearbyintf(v*inv-off)+off));r[j]=u;dot+=v*u;ss+=u*u;}
float t=float((_Float16)(dot/max(ss,1e-9f)));float err=t*(ss*t-2*dot);
if(err<best){
best=err;
#pragma omp simd
for(int j=0;j<G;j++)y[i+j]=r[j]*t;
}
}
}}
extern "C" void reduce(float*x,float*y,int n,int bits,int adapt){
if(bits==2)quant<128,4>(x,y,n,adapt);else if(bits==3)quant<128,8>(x,y,n,adapt);else quant<128,16>(x,y,n,adapt);
}
