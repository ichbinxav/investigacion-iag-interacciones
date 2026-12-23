// Capa minima SSSE3 -> NEON para compilar lab.cpp sin cambiarlo.
#pragma once
#include <arm_neon.h>
#include <cstring>
typedef uint8x16_t __m128i;
inline __m128i _mm_setr_epi8(int a,int b,int c,int d,int e,int f,int g,int h,int i,int j,int k,int l,int m,int n,int o,int p){
 unsigned char v[16]={(unsigned char)a,(unsigned char)b,(unsigned char)c,(unsigned char)d,(unsigned char)e,(unsigned char)f,(unsigned char)g,(unsigned char)h,(unsigned char)i,(unsigned char)j,(unsigned char)k,(unsigned char)l,(unsigned char)m,(unsigned char)n,(unsigned char)o,(unsigned char)p};return vld1q_u8(v);}
inline __m128i _mm_shuffle_epi8(__m128i a,__m128i b){return vqtbl1q_u8(a,b);} // indices 0..15
inline __m128i _mm_cmpeq_epi8(__m128i a,__m128i b){return vceqq_u8(a,b);}
inline int _mm_movemask_epi8(__m128i x){return vminvq_u8(x)==255?65535:0;} // solo se usa como "todos iguales"
inline long long _mm_cvtsi128_si64(__m128i x){return (long long)vgetq_lane_u64(vreinterpretq_u64_u8(x),0);}
