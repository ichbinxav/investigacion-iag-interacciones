// Traduccion minima de SSSE3 a NEON para ejecutar h66.cpp en ARM
#pragma once
#include <arm_neon.h>
typedef int64x2_t __m128i;
static inline __m128i _mm_setr_epi8(char a,char b,char c,char d,char e,char f,char g,char h,char i,char j,char k,char l,char m,char n,char o,char p){signed char v[16]={(signed char)a,(signed char)b,(signed char)c,(signed char)d,(signed char)e,(signed char)f,(signed char)g,(signed char)h,(signed char)i,(signed char)j,(signed char)k,(signed char)l,(signed char)m,(signed char)n,(signed char)o,(signed char)p};return vreinterpretq_s64_s8(vld1q_s8(v));}
static inline __m128i _mm_shuffle_epi8(__m128i a,__m128i b){return vreinterpretq_s64_u8(vqtbl1q_u8(vreinterpretq_u8_s64(a),vandq_u8(vreinterpretq_u8_s64(b),vdupq_n_u8(0x8f))));}
static inline __m128i _mm_cmpeq_epi8(__m128i a,__m128i b){return vreinterpretq_s64_u8(vceqq_u8(vreinterpretq_u8_s64(a),vreinterpretq_u8_s64(b)));}
static inline int _mm_movemask_epi8(__m128i a){return vminvq_u8(vreinterpretq_u8_s64(a))==255?65535:0;} // solo se compara con 65535
static inline long long _mm_cvtsi128_si64(__m128i a){return vgetq_lane_s64(a,0);}
