#include "codec.cpp"
#include <cstdio>
#include <random>
#include <vector>
int main(int argc,char**argv){
  double mag=atof(argv[1]); int b=4,levels=2<<b,n=128*4;
  std::vector<float> x(n),y(n),sign(128,1.f),lut(levels);
  std::mt19937 g(7); std::normal_distribution<float> nd(0,1);
  for(int i=0;i<n;i++)x[i]=nd(g)*mag;
  for(int i=0;i<128;i++)sign[i]=(g()&1)?1.f:-1.f;
  for(int j=0;j<levels;j++)lut[j]=(float)(0.3*(j-(levels-1)/2.0));
  std::vector<unsigned char> o(4*(16*b+2));
  encode22(x.data(),y.data(),n,b,sign.data(),lut.data(),o.data(),3,1);
  printf("mag=%g  y[0]=%g  finito=%d\n",mag,y[0],std::isfinite(y[0]));
  return 0;
}
