// Descodificador EXL3 transcrito paso a paso del nucleo oficial (exllamav3 v0.0.38, commit c18e9b40):
//   exl3_dq.cuh: dq<bits,cb>   codebook.cuh: decode_3inst<1> (mcg)   reconstruct.cu: reconstruct_kernel
// Independiente de dec.py: lee uint32 como la GPU, sin desempaquetar bits ni usar la tabla de permutacion.
#include <stdint.h>
#include <string.h>
typedef __fp16 half;
static inline half d3(uint32_t w){                       // decode_3inst<1>
  uint32_t x=w*0xCBAC1FEDu; x=(x&0x8fff8fffu)^0x3b603b60u; // lop3 0x6a = (a&b)^c
  half h[2]; memcpy(h,&x,4); return (half)((float)h[0]+(float)h[1]); }  // __hadd redondea a half
static inline half dq(const uint32_t*p,int t,int bits){   // dq<bits,cb>
  int b0=t*bits+bits-16+256*bits,b1=b0+16,i0=b0/32,i1=(b1-1)/32,s0=(i1+1)*32-b1,n=bits*256/32;
  uint64_t m=((uint64_t)p[i0%n]<<32)|p[i1%n]; return d3((uint32_t)(m>>s0)&0xffff); }
// packed: tiles_k x tiles_n x 16*bits uint16; out: (16 tiles_k) x (16 tiles_n) half
void reconstruye(const uint16_t*packed,half*out,int tk0,int tk1,int tn,int bits){
  int ps=16*bits,cols=tn*16; uint32_t s[128];
  for(int k=tk0;k<tk1;k++)for(int n=0;n<tn;n++){
    memcpy(s,packed+((long)k*tn+n)*ps,ps*2); half f[32][8],tile[16][16];
    for(int l=0;l<32;l++)for(int j=0;j<8;j++)f[l][j]=dq(s,l*8+j,bits);      // frag[j/4][(j%4)/2].{lo,hi}
    for(int l=0;l<32;l++)if(!(l&4)){                                       // shfl_down 4: vecino l+4
      int r0=(l%4)*2,r[4]={r0,r0+1,r0+8,r0+9},c0=l/8,c1=c0+4;              // columnas en half2
      for(int q=0;q<4;q++){tile[r[q]][2*c0]=f[l][q];tile[r[q]][2*c0+1]=f[l+4][q];
                           tile[r[q]][2*c1]=f[l][4+q];tile[r[q]][2*c1+1]=f[l+4][4+q];}}
    for(int r=0;r<16;r++)memcpy(out+((long)k*16+r)*cols+n*16,tile[r],32);} }
