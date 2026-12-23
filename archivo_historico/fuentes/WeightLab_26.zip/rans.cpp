#include <stdint.h>
#include <stddef.h>
extern "C" size_t enc(const uint8_t* d,const uint8_t* c,size_t n,const uint16_t* f,const uint16_t* s,uint8_t* out){
 uint32_t x=1u<<23; size_t p=0;
 for(size_t i=n;i--;){unsigned k=256*c[i]+d[i], v=f[k]; if(!v)return 0;
  while(x>=((1u<<19)*v)){out[p++]=x&255;x>>=8;}
  x=((x/v)<<12)+(x%v)+s[k];}
 for(int i=0;i<4;i++){out[p++]=x&255;x>>=8;} return p;
}
extern "C" int dec(const uint8_t* in,size_t p,const uint8_t* c,size_t n,const uint16_t* f,const uint16_t* s,const uint8_t* lut,uint8_t* out){
 if(p<4)return 0;uint32_t x=0;for(int i=0;i<4;i++)x=(x<<8)|in[--p];
 for(size_t i=0;i<n;i++){unsigned a=x&4095, g=c[i], b=lut[g*4096+a], k=g*256+b; out[i]=b; x=f[k]*(x>>12)+a-s[k];while(x<(1u<<23)){if(!p)return 0;x=(x<<8)|in[--p];}}
 return p==0 && x==(1u<<23);
}
