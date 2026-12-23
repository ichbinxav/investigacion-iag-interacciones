#include <cmath>
#include <algorithm>
extern "C" void round26(float* x,int groups,int bits){
 float high=float((1<<bits)-1)*.5f;
 #pragma omp parallel for schedule(static)
 for(int g=0;g<groups;g++){
  float *v=x+128*g,ss=0;
  for(int j=0;j<128;j++)ss+=v[j]*v[j];
  if(ss==0)continue;
  float s=std::sqrt(ss/128)*(bits==2?.995f:bits==3?.587f:.337f);
  for(int it=0;it<2;it++){
   float inv=1/s,xy=0,xx=0;
   for(int j=0;j<128;j++){
    float q=std::clamp(std::floor(v[j]*inv)+.5f,-high,high);
    xy+=q*v[j];xx+=q*q;
   }
   s=xy/xx;
  }
  s=std::max(float((_Float16)s),5.96046448e-8f);
  float inv=1/s;
  for(int j=0;j<128;j++)v[j]=std::clamp(std::floor(v[j]*inv)+.5f,-high,high)*s;
 }
}
