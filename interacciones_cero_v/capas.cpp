#include <immintrin.h>
#include <cstdint>
extern "C" void filas(int n,int d,const int8_t* codes,const float* row,const float* col,float*out){
 for(int i=0;i<n;++i){
  auto r=_mm512_set1_ps(row[i]);
  for(int j=0;j<d;j+=16){
   auto v=_mm512_cvtepi32_ps(_mm512_cvtepi8_epi32(_mm_loadu_si128((const __m128i*)(codes+i*d+j))));
   _mm512_storeu_ps(out+i*d+j,_mm512_div_ps(_mm512_mul_ps(v,r),_mm512_loadu_ps(col+j)));
  }
 }
}
