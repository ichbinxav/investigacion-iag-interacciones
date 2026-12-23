#include "codec.cpp"
#include <cstdio>
#include <cmath>
#include <vector>
static std::vector<float> rd(const char*p){FILE*f=fopen(p,"rb");fseek(f,0,SEEK_END);long n=ftell(f)/4;fseek(f,0,SEEK_SET);std::vector<float>v(n);fread(v.data(),4,n,f);fclose(f);return v;}
int main(int argc,char**argv){
  std::vector<float> x=rd(argv[1]); long n=(x.size()/128)*128;
  std::vector<float> sign=rd("sign.f32");
  for(int b=2;b<=4;b++){
    char nm[32]; snprintf(nm,32,"lut%d.f32",b); std::vector<float> lut=rd(nm);
    std::vector<float> y(n); std::vector<unsigned char> o((n/128)*(16*b+2));
    for(int rot=0;rot<2;rot++){
      encode22(x.data(),y.data(),n,b,sign.data(),lut.data(),o.data(),3,rot);
      double s=0; for(long i=0;i<n;i++) s+=double(x[i]-y[i])*double(x[i]-y[i]);
      printf("b=%d rot=%d  SSE=%.6g finito=%d\n",b,rot,s,(int)std::isfinite(s));
    }
    scalar22(x.data(),y.data(),n,b,o.data(),3);
    double s=0; for(long i=0;i<n;i++) s+=double(x[i]-y[i])*double(x[i]-y[i]);
    printf("b=%d escalar  SSE=%.6g\n",b,s);
  }
  return 0;
}
