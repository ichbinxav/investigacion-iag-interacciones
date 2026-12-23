#include <immintrin.h>
#include <cstdlib>
#include <omp.h>
#include <algorithm>
#include <cstdint>
using namespace std;
extern "C" void mm(float*a,uint16_t*b,float*c,int m,int n,int k,int threads){
auto A=(uint32_t*)aligned_alloc(64,size_t(m)*k*2);
auto B=(uint32_t*)aligned_alloc(64,size_t(n)*k*2);
int K=k/2;
#pragma omp parallel num_threads(threads)
{
#pragma omp for
for(int i=0;i<m*k;i+=32)_mm512_storeu_si512(A+i/2,(__m512i)_mm512_cvtne2ps_pbh(_mm512_loadu_ps(a+i+16),_mm512_loadu_ps(a+i)));
#pragma omp for
for(int j=0;j<n;j+=32)
for(int u=0;u<K;u++){
 const __m512i idx=_mm512_set_epi16(31,15,30,14,29,13,28,12,27,11,26,10,25,9,24,8,23,7,22,6,21,5,20,4,19,3,18,2,17,1,16,0);
 for(int r=0;r<32;r+=16){
 auto q=_mm512_inserti64x4(_mm512_castsi256_si512(_mm256_loadu_si256((__m256i*)(b+2*u*n+j+r))),_mm256_loadu_si256((__m256i*)(b+(2*u+1)*n+j+r)),1);
 _mm512_storeu_si512(B+j*K+u*32+r,_mm512_permutexvar_epi16(idx,(__m512i)q));
 }
}
#pragma omp for collapse(2) schedule(static)
for(int ii=0;ii<m;ii+=96)
for(int jj=0;jj<n;jj+=256)
 for(int p=0;p<K;p+=256)
 for(int j=jj;j<min(n,jj+256);j+=32)
 for(int i=ii;i<min(m,ii+96);i+=8){
__m512 v[16];
#pragma GCC unroll 16
for(int h=0;h<16;h++) v[h]=p?_mm512_loadu_ps(c+(i+h/2)*n+j+16*(h%2)):_mm512_setzero_ps();
for(int u=p;u<min(p+256,K);u++){
auto b0=(__m512bh)_mm512_load_si512(B+j*K+u*32);
auto b1=(__m512bh)_mm512_load_si512(B+j*K+u*32+16);
#pragma GCC unroll 8
for(int r=0;r<8;r++){auto x=(__m512bh)_mm512_set1_epi32(A[(i+r)*K+u]);v[r*2]=_mm512_dpbf16_ps(v[r*2],x,b0);v[r*2+1]=_mm512_dpbf16_ps(v[r*2+1],x,b1);}
}
#pragma GCC unroll 16
for(int h=0;h<16;h++)_mm512_storeu_ps(c+(i+h/2)*n+j+16*(h%2),v[h]);
}
}
free(A);free(B);
}

extern "C" void pack(float*b,uint16_t*c,int n){
for(int i=0;i<n;i+=32)_mm512_storeu_si512(c+i,(__m512i)_mm512_cvtne2ps_pbh(_mm512_loadu_ps(b+i+16),_mm512_loadu_ps(b+i)));
}
