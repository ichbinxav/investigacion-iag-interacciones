// Nearest E8 point in D8 union ((1/2)^8 + D8). Native x86-64 AVX2, FMA, OpenMP.
#include <immintrin.h>
#include <stdint.h>
#include <stddef.h>
#include <omp.h>
#include <algorithm>
#include <cmath>

using V=__m256;
using I=__m256i;
static inline V reduceMax(V v) {
    v=_mm256_max_ps(v,_mm256_permute2f128_ps(v,v,1));
    v=_mm256_max_ps(v,_mm256_permute_ps(v,0x4e));
    return _mm256_max_ps(v,_mm256_permute_ps(v,0xb1));
}
static inline float sum8(V v) {
    __m128 s=_mm_add_ps(_mm256_castps256_ps128(v),_mm256_extractf128_ps(v,1));
    s=_mm_add_ps(s,_mm_movehl_ps(s,s));
    return _mm_cvtss_f32(_mm_add_ss(s,_mm_shuffle_ps(s,s,0x55)));
}
static inline V d8(V x,V q,V shift) {
    // When parity is odd the minimal penalty is 1-2*max(abs(x-q)).
    // Select the lowest coordinate index among equal residual magnitudes.
    const V sign=_mm256_set1_ps(-0.0f);
    const V diff=_mm256_sub_ps(x,q);
    V a=_mm256_andnot_ps(sign,diff);
    int ties=_mm256_movemask_ps(_mm256_cmp_ps(a,reduceMax(a),_CMP_EQ_OQ));
    int parity=_mm256_movemask_ps(_mm256_castsi256_ps(
             _mm256_slli_epi32(_mm256_cvttps_epi32(_mm256_sub_ps(q,shift)),31)));
    int mask=(ties & -ties) * __builtin_parity((unsigned)parity);
    const I bits=_mm256_setr_epi32(1,2,4,8,16,32,64,128);
    const I select=_mm256_cmpeq_epi32(_mm256_and_si256(bits,_mm256_set1_epi32(mask)),bits);
    V step=_mm256_or_ps(_mm256_and_ps(diff,sign),_mm256_set1_ps(1.0f));
    return _mm256_add_ps(q,_mm256_and_ps(_mm256_castsi256_ps(select),step));
}
static inline V e8(V x, int16_t *sym, int &bad) {
    const V half=_mm256_set1_ps(.5f);
    const V a=d8(x,_mm256_round_ps(x,_MM_FROUND_TO_NEAREST_INT|_MM_FROUND_NO_EXC),_mm256_setzero_ps());
    const V b=d8(x,_mm256_add_ps(_mm256_floor_ps(x),half),half);
    const V da=_mm256_sub_ps(x,a), db=_mm256_sub_ps(x,b);
    int h=sum8(_mm256_mul_ps(db,db)) < sum8(_mm256_mul_ps(da,da));
    const V y=h? b : a;
    // Keep an explicit range check to reject nonfinite/overflowing source data.
    V mag=_mm256_andnot_ps(_mm256_set1_ps(-0.0f),x);
    bad |= _mm256_movemask_ps(_mm256_cmp_ps(mag,_mm256_set1_ps(32765.f),_CMP_NLE_UQ));
    I n=_mm256_cvttps_epi32(_mm256_sub_ps(y,_mm256_set1_ps(.5f*h)));
    n=_mm256_or_si256(_mm256_and_si256(n,_mm256_setr_epi32(-1,-1,-1,-1,-1,-1,-1,-2)),
                      _mm256_setr_epi32(0,0,0,0,0,0,0,h));
    const __m128i symbols=_mm_packs_epi32(_mm256_castsi256_si128(n),_mm256_extracti128_si256(n,1));
    _mm_storeu_si128((__m128i*)sym,symbols);
    return y;
}
static inline int threads() {
    return std::min(omp_get_max_threads(),6);
}
extern "C" int quantize(const float *x,float *q,int16_t *s,ptrdiff_t n) {
    int bad=0;
    #pragma omp parallel for schedule(static) if(n>=2048) num_threads(threads()) reduction(|:bad)
    for (ptrdiff_t i=0;i<n;++i)
        _mm256_storeu_ps(q+i*8,e8(_mm256_loadu_ps(x+i*8),s+i*8,bad));
    return bad;
}
extern "C" void recover(const int16_t *s,float *q,ptrdiff_t n) {
    #pragma omp parallel for schedule(static) if(n>=8192) num_threads(threads())
    for (ptrdiff_t i=0;i<n;++i) {
        I a=_mm256_cvtepi16_epi32(_mm_loadu_si128((const __m128i*)(s+i*8)));
        int h=s[8*i+7]&1;
        unsigned p=_mm256_movemask_ps(_mm256_castsi256_ps(_mm256_slli_epi32(a,31)));
        a=_mm256_xor_si256(a,_mm256_setr_epi32(0,0,0,0,0,0,0,__builtin_parity(p)));
        V z=_mm256_add_ps(_mm256_cvtepi32_ps(a),_mm256_set1_ps(h*.5f));
        _mm256_storeu_ps(q+i*8,z);
    }
}
extern "C" int feedback(const float *x,const float *t,float *q,int16_t *s,ptrdiff_t m,int d) {
    if(d<=0 || d>128 || (d&7))return -1;
    int bad=0;
    #pragma omp parallel for schedule(static) if(m*d>=16384) num_threads(threads()) reduction(|:bad)
    for(ptrdiff_t i=0;i<m;++i) {
        const ptrdiff_t off=i*d;
        alignas(32) float acc[128];
        for (int j=0;j<d;j+=8)
            _mm256_store_ps(acc+j,_mm256_loadu_ps(x+off+j));
        for (int j=0;j<d;j+=8) {
            V z=_mm256_load_ps(acc+j);
            V y=e8(z,s+off+j,bad);
            _mm256_storeu_ps(q+off+j,y);
            if(j+8==d)break;
            alignas(32) float r[8];
            _mm256_store_ps(r,_mm256_sub_ps(z,y));
            for(int k=j+8;k<d;k+=8) {
                V v=_mm256_load_ps(acc+k);
                #pragma GCC unroll 8
                for(int l=0;l<8;++l)
                    v=_mm256_fmadd_ps(_mm256_broadcast_ss(r+l),_mm256_loadu_ps(t+(j+l)*d+k),v);
                _mm256_store_ps(acc+k,v);
            }
        }
    }
    return bad;
}
