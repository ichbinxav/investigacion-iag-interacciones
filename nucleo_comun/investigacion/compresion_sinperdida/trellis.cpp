// Copia de exl3_05B/revision/nuestro/emula.cpp mas "estados", que devuelve el indice de 16 bits elegido en cada peso
// Emulacion en CPU del nucleo quantize_tiles de EXL3 (commit c18e9b40), en media precision como el original. Libro mcg.
#include <cstdint>
#include <cstring>
#include <vector>
typedef _Float16 h;
static h D[65536];static int listo=0;
extern "C" void prepara(){for(uint32_t w=0;w<65536;w++){uint32_t x=w*0xCBAC1FEDu;x=(x&0x8fff8fffu)^0x3b603b60u;h a[2];memcpy(a,&x,4);D[w]=(h)((float)a[0]+(float)a[1]);}listo=1;}
extern "C" void tabla(float*o){for(int i=0;i<65536;i++)o[i]=D[i];}
static int pasa(const h*t,int K,int roll,int pre,h*c0,h*c1,uint16_t*ed,h*ex){
 const int S=65536>>K,Kr=16-K,Q=1<<K;const h INF=__builtin_inff16();h*a=c0,*b=c1;
 for(int i=0;i<256;i++){int ri=(i+roll)%256;h w=t[ri];uint16_t*e=ed+(long)ri*S;
  for(int k=0;k<Q;k++){const h*d=D+((long)k<<Kr);int base=k<<(Kr-K);
   // coste de la arista de entrada, repetido Q veces
   if(i==0){for(int o=0;o<S;o++)ex[o]=0;if(pre>=0)for(int o=0;o<S;o++)if((base|(o>>K))!=pre)ex[o]=INF;}
   else for(int g=0;g<(S>>K);g++){h v=a[base|g];for(int j=0;j<Q;j++)ex[g*Q+j]=v;}
   if(k==0)for(int o=0;o<S;o++){h q=d[o]-w;b[o]=__builtin_fmaf16(q,q,ex[o]);e[o]=0;}
   else for(int o=0;o<S;o++){h q=d[o]-w;h z=__builtin_fmaf16(q,q,ex[o]);uint16_t m=z<b[o]?0xffff:0;e[o]=(e[o]&~m)|(k&m);b[o]=z<b[o]?z:b[o];}
  }
  h*s=a;a=b;b=s;}
 int m=0;for(int o=1;o<S;o++)if(a[o]<a[m])m=o;return m;}
extern "C" void teselas(const float*x,float*y,long n,int K){
 const int S=65536>>K,Kr=16-K;std::vector<h>c(3*S);std::vector<uint16_t>ed(256L*S);h t[256];
 for(long g=0;g<n;g++){for(int i=0;i<256;i++)t[i]=(h)x[256*g+i];
  auto prev=[&](int ri,int edge){int k=ed[(long)ri*S+edge];return (k<<(Kr-K))|(edge>>K);};
  int e=pasa(t,K,128,-1,&c[0],&c[S],ed.data(),&c[2*S]);
  for(int i=255;i>=0;i--){int ri=(i+128)%256;e=prev(ri,e);if(ri==0)break;}
  pasa(t,K,0,e,&c[0],&c[S],ed.data(),&c[2*S]);
  for(int i=255;i>=0;i--){int p=prev(i,e);y[256*g+i]=D[((p<<K)|e)&0xffff];e=p;}}}
extern "C" void estados(const float*x,uint16_t*y,long n,int K){
 const int S=65536>>K,Kr=16-K;std::vector<h>c(3*S);std::vector<uint16_t>ed(256L*S);h t[256];
 for(long g=0;g<n;g++){for(int i=0;i<256;i++)t[i]=(h)x[256*g+i];
  auto prev=[&](int ri,int edge){int k=ed[(long)ri*S+edge];return (k<<(Kr-K))|(edge>>K);};
  int e=pasa(t,K,128,-1,&c[0],&c[S],ed.data(),&c[2*S]);
  for(int i=255;i>=0;i--){int ri=(i+128)%256;e=prev(ri,e);if(ri==0)break;}
  pasa(t,K,0,e,&c[0],&c[S],ed.data(),&c[2*S]);
  for(int i=255;i>=0;i--){int p=prev(i,e);y[256*g+i]=((p<<K)|e)&0xffff;e=p;}}}
