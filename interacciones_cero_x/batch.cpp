#include "../interacciones_cero_ix/core.cpp"
constexpr int B=8;
extern "C" void batch(int n,const float*W,const float*X,const float*u,const int8_t*q,
 const double*m,const int*idx,const double*bound,int*out){
 Best best[B];double step[B],err[B],ux[B],nx[B];
 alignas(64) uint8_t bytes[B][D];
 int full=0,scanned=0;
 for(int t=0;t<B;t++){
   const float*x=X+D*t;
   ux[t]=exact(u,x);nx[t]=sqrt(exact(x,x));
   double v[D],mx=0;
   for(int k=0;k<D;k++){v[k]=x[k]-ux[t]*u[k];mx=max(mx,abs(v[k]));}
   step[t]=mx?mx/127:1;double e=0;
   for(int k=0;k<D;k++){
    int z=lrint(v[k]/step[t]);bytes[t][k]=128+z;
    double d=v[k]-step[t]*z;e+=d*d;
   }
   err[t]=sqrt(e);
   for(int i=0;i<64;i++)best[t].add({exact(W+i*D,x),i});
 }
 for(int i=0;i<n-64;i+=16){
    bool done=true;
    for(int t=0;t<B;t++)if(bound[i/16]*nx[t]+1e-4>=best[t].a[2].v)done=false;
    if(done)break;
    scanned+=16;
    for(int j=i;j<i+16;j++){
      __m512i acc[B]={};
      for(int k=0;k<D;k+=64){
        auto row=_mm512_loadu_si512(q+j*D+k);
        #pragma GCC unroll 8
        for(int t=0;t<B;t++)acc[t]=_mm512_dpbusd_epi32(acc[t],_mm512_load_si512(bytes[t]+k),row);
      }
      auto r=m+5*j;
      #pragma GCC unroll 8
      for(int t=0;t<B;t++){
        double score=(_mm512_reduce_add_epi32(acc[t])-r[4])*step[t]*r[0]+ux[t]*r[3];
        double up=score+nx[t]*r[1]+err[t]*r[2]+1e-4;
        if(up>=best[t].a[2].v){
           int id=idx[j];full++;best[t].add({exact(W+id*D,X+t*D),id});
        }
      }
    }
 }
 for(int t=0;t<B;t++)best[t].save(out+4*t);
 out[32]=scanned;out[33]=full+64*B;
}
