#pragma once
#include <immintrin.h>
#include <cstdint>
#include <cstring>
#include <limits>
#include <utility>
#ifdef __FAST_MATH__
#error "Usar IEEE-754 sin fast-math"
#endif

namespace xi {
static_assert(sizeof(float)==4 && sizeof(double)==8 &&
              std::numeric_limits<float>::is_iec559 &&
              std::numeric_limits<double>::is_iec559, "Se requiere binary32 y binary64");

// Cada fila tiene exactamente 512 elementos finitos. Guardar filas y estado
// inmutables hasta terminar el ranking. Menor índice gana los empates.
class Top {
    static constexpr int dim=512, limbs=9;
    using wide=__int128;
    using U=std::uint64_t;
    struct Row {
        const float* w;
        double lo,hi;
        int index;
        bool ready;
        U digits[limbs];
    };
    Row rows[4];
    int order[4]={0,1,2,3};
    int used=0, ambiguous=0;

    static inline std::uint32_t bits(const float* p) {
        std::uint32_t u;
        std::memcpy(&u,p,4);
        return u;
    }
    // Con las entradas finitas el producto y los extremos caben en binary64.
    static inline double outward(double d,bool up) {
        if(d==0) return up?std::numeric_limits<double>::denorm_min():
                            -std::numeric_limits<double>::denorm_min();
        U u;std::memcpy(&u,&d,8);
        if((d>0)==up) ++u; else --u;
        std::memcpy(&d,&u,8);
        return d;
    }
    static inline void interval(Row& r,const float* x) {
        __m512d s=_mm512_setzero_pd(), mag=_mm512_setzero_pd();
        for(int k=0;k<dim;k+=8) {
            auto a=_mm512_cvtps_pd(_mm256_loadu_ps(r.w+k));
            auto b=_mm512_cvtps_pd(_mm256_loadu_ps(x+k));
            auto p=_mm512_mul_pd(a,b);
            s=_mm512_add_pd(s,p);
            auto abs_p=_mm512_castsi512_pd(_mm512_and_si512(
                   _mm512_castpd_si512(p),_mm512_set1_epi64(0x7fffffffffffffffLL)));
            mag=_mm512_add_pd(mag,abs_p);
        }
        double v=_mm512_reduce_add_pd(s), m=_mm512_reduce_add_pd(mag);
        if(m==0) {r.lo=r.hi=0;return;}
        double e=0x1p-44*m;
        r.lo=outward(v-e,false);
        r.hi=outward(v+e,true);
    }
    // El producto real es un múltiplo entero de 2^-298.
    // 48+506+9=563 bits de magnitud. 9 palabras bastan con signo.
    [[gnu::noinline]] static void refine(Row& r,const float* x) {
        wide bins[limbs]={};
        for(int j=0;j<dim;j++) {
            auto a=bits(r.w+j), b=bits(x+j);
            unsigned e=(a>>23)&255, f=(b>>23)&255;
            U am=(a&0x7fffffU)|(e?0x800000U:0);
            U bm=(b&0x7fffffU)|(f?0x800000U:0);
            unsigned shift=(e?e-1:0)+(f?f-1:0);
            wide z=wide(am*bm)<<(shift&63);
            bins[shift>>6]+=((a^b)>>31)?-z:z;
        }
        for(int j=0;j<limbs-1;j++){
            U d=U(bins[j]);
            r.digits[j]=d;
            bins[j+1]+=(bins[j]-wide(d))/(wide(1)<<64);
        }
        r.digits[limbs-1]=U(bins[limbs-1])^(U(1)<<63);
        r.ready=true;
    }
    inline bool beats(Row& a,Row& b,const float* x) {
        if(a.hi<b.lo)return false;
        if(a.lo>b.hi)return true;
        if(a.lo==a.hi && b.lo==b.hi)return a.index<b.index;
        ++ambiguous;
        if(!a.ready)refine(a,x);
        if(!b.ready)refine(b,x);
        for(int j=limbs-1;j>=0;j--)
            if(a.digits[j]!=b.digits[j])return a.digits[j]>b.digits[j];
        return a.index<b.index;
    }
public:
    // Requiere RN, sin FTZ ni DAZ y sin reasociación.
    static bool environment_ok() {
        return (_mm_getcsr() & ((1u<<6)|(3u<<13)|(1u<<15)))==0;
    }
    void add(int i,const float* w,const float* x) {
        int p=used;
        Row& r=rows[order[p]];
        r.index=i; r.w=w; r.ready=false;
        interval(r,x);
        while(p>0 && beats(r,rows[order[p-1]],x)){
            std::swap(order[p],order[p-1]);
            --p;
        }
        if(used<3)++used;
    }
    double floor() const {
        return used<3?-std::numeric_limits<double>::infinity():rows[order[2]].lo;
    }
    int id(int rank) const {
        return rank>=0 && rank<used?rows[order[rank]].index:-1;
    }
    int fallbacks() const {return ambiguous;}
};
} // namespace xi
