#include "ggml-quants.h"
#include "quants.h"
#define API __attribute__((visibility("default")))
#define CASE(N,A,B) case N: {block_##B z[16]; if(!y){quantize_row_##A##_ref(x,w,512*2048);return sizeof(block_##A)*8*(N%2?2:16)/512.0;}quantize_row_##B(x,z,512);for(int i=0;i<2048;i++)ggml_vec_dot_##A##_##B(512,y+i,0,((block_##A*)w)+i*(N%2?2:16),0,z,0,1);break;}
API float gg(int m,void*w,float*x,float*y){switch(m){CASE(0,q4_0,q8_0) CASE(1,q4_K,q8_K) CASE(2,iq4_nl,q8_0) CASE(3,iq4_xs,q8_K)}return 0;}
