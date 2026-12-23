#include <immintrin.h>
#define V __m512
#define L _mm512_loadu_ps
#define F _mm512_fmadd_ps
#define M _mm512_mul_ps
void run(unsigned char*q,float*s,float*b,float*x,float*y,int mode){
V t[2]={L(b),L(b+16)};
for(int i=0;i<2048;i++){
V a=_mm512_setzero_ps();
for(int j=0;j<4;j++){
int g=i*4+j;
V r=_mm512_setzero_ps(),scale=_mm512_set1_ps(s[g]),book=t[s[8192+g]>0];
if(!mode) book=M(book,scale);
for(int k=0;k<64;k+=16){
__m512i u=_mm512_cvtepu8_epi32(_mm_loadu_si128((void*)(q+64*g+k)));
float*z=x+j*128+k;
r=F(_mm512_permutexvar_ps(u,book),L(z),r);
r=F(_mm512_permutexvar_ps(_mm512_srli_epi32(u,4),book),L(z+64),r);
}
a=mode?F(r,scale,a):_mm512_add_ps(a,r);
}
y[i]=_mm512_reduce_add_ps(a);
}}
void dense(float*w,float*x,float*y){
for(int i=0;i<2048;i++,w+=512){
V a=_mm512_setzero_ps(),b=a,c=a,d=a;
for(int j=0;j<512;j+=64){
a=F(L(w+j),L(x+j),a);b=F(L(w+j+16),L(x+j+16),b);
c=F(L(w+j+32),L(x+j+32),c);d=F(L(w+j+48),L(x+j+48),d);}
y[i]=_mm512_reduce_add_ps(_mm512_add_ps(_mm512_add_ps(a,b),_mm512_add_ps(c,d)));
}}
