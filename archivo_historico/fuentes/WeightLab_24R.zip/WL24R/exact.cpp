#include <cstdio>
#include <cmath>
struct Solver{
 double G[28][28],v[28],opt;unsigned mask;
 template<int k>void visit(int p,unsigned m,double c){
  for(int j=p;j<=28-k;j++){
   double a=c+v[j];unsigned b=m|(1u<<j);
   if constexpr(k==1){if(a<opt){opt=a;mask=b;}}
   else{for(int i=j+1;i<28;i++)v[i]+=G[j][i];visit<k-1>(j+1,b,a);for(int i=j+1;i<28;i++)v[i]-=G[j][i];}
  }
 }
};
int main(int argc,char**argv){
 Solver A[32];FILE*f=fopen(argv[1],"rb");if(!f)return 1;
 for(auto &a:A){if(fread(a.G,8,784,f)!=784||fread(a.v,8,28,f)!=28)return 2;a.opt=INFINITY;}
 #pragma omp parallel for
 for(int i=0;i<32;i++)A[i].visit<10>(0,0,0);
 for(auto &a:A)printf("%u %.16g\n",a.mask,a.opt);
}
