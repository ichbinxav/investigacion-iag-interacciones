#include <algorithm>
#include <cmath>
#include <cstdint>
#include <immintrin.h>
#include <cstdio>
using namespace std;
// Dos matrices de errores. Forma (filas,28,n). D = error3 - error4.
// Para cada fila, los diez grupos que se guardan a cuatro bits.
extern "C" void escoger(float *lo,float *hi,int n,int rows, unsigned char *masks, int nt){
constexpr int G=28,K=10;
#pragma omp parallel for num_threads(nt) schedule(static)
for(int r=0;r<rows;r++){
 const float *A=lo+r*G*n,*B=hi+r*G*n;
 alignas(64) float res[256]={},d[G][256],gram[G][G],local[G],base[G];
 for(int j=0;j<G;j++){
   float local1=0;
#pragma omp simd reduction(+:local1)
   for(int t=0;t<n;t++){
    float a=A[j*n+t],b=B[j*n+t];
    res[t]+=a;d[j][t]=a-b;local1+=a*a-b*b;
   }
   local[j]=local1;
 }
 for(int j=0;j<G;j++){
   for(int k=0;k<=j;k++){
    float s=0;
#pragma omp simd reduction(+:s)
    for(int t=0;t<n;t++)s+=d[j][t]*d[k][t];
    gram[j][k]=gram[k][j]=s;
   }
   float x=0;
#pragma omp simd reduction(+:x)
   for(int t=0;t<n;t++)x+=res[t]*d[j][t];
   base[j]=2*x-gram[j][j];
 }
 const float alpha[3]={0,1,.20f};
 for(int method=0;method<3;method++){
  float lambda=alpha[method];float gain[G];
  auto mask=masks+(method*rows+r)*G;
  for(int j=0;j<G;j++){gain[j]=local[j]*(1-lambda)+lambda*base[j];mask[j]=0;}
  for(int q=0;q<K;q++){
    int best=-1;
    for(int j=0;j<G;j++)if(!mask[j]&&(best<0||gain[j]>gain[best]))best=j;
    mask[best]=1;
    for(int j=0;j<G;j++)gain[j]-=2*lambda*gram[j][best];
  }
  if(method==0)continue;
  for(int it=0;it<6;it++){
    float top=1e-10f;int a=-1,b=-1;
    for(int i=0;i<G;i++)if(mask[i])for(int j=0;j<G;j++)if(!mask[j]){
       float g=gain[j]-gain[i]+2*lambda*(gram[j][i]-gram[i][i]);
       if(g>top){top=g;a=i;b=j;}
    }
    if(a<0)break;
    mask[a]=0;mask[b]=1;
    for(int j=0;j<G;j++)gain[j]+=2*lambda*(gram[j][a]-gram[j][b]);
  }
 }
}
}
extern "C" void roundbf(float *a,int n,int nt){
#pragma omp parallel for num_threads(nt)
for(int i=0;i<n;i+=16){
 auto q=_mm512_cvtneps_pbh(_mm512_loadu_ps(a+i));
 _mm512_storeu_ps(a+i,_mm512_cvtpbh_ps(q));
}
}
