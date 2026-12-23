#include <metal_stdlib>
using namespace metal;
// Filas Q4_K (144 B/bloque), Q5_K (176), Q6_K (210). Los desplazamientos solo garantizan 2 bytes de alineacion: packed_uchar4.
#define P device const uchar*
#define P4 device const uchar4*   // v2: filas y bloques de 144/176 B alineados a 4
// bloques de 210 B: solo alineados a 2, se leen 2 ushort
inline uchar4 u4(device const uchar*p,uint i){ return as_type<uchar4>(ushort2(((device const packed_ushort2*)p)[i])); }
inline float4 c4(device const uchar*p,uint i){ return float4(as_type<char4>(ushort2(((device const packed_ushort2*)p)[i]))); }
inline void esc(P p,thread float4&a,thread float4&b,thread float4&c,thread float4&e){ uchar4 u=uchar4(((P4)p)[0]),v=uchar4(((P4)p)[1]),w=uchar4(((P4)p)[2]); a=float4(u&63); b=float4((w&15)|((u>>6)<<4)); c=float4(v&63); e=float4((w>>4)|((v>>6)<<4)); }
// ---- una entrada: x en float4, bs = sumas de x por grupos de 32 (en float4)
inline float f4(P b,device const float4*x,device const float4*bs){ float acc=0; for(uint n=0;n<14;n++,b+=144,x+=64,bs+=2){ device const half*h=(device const half*)b; float4 a,c,ma,mc; esc(b+4,a,c,ma,mc); P4 q=(P4)(b+16); float S=0;
  for(uint g=0;g<4;g++){ float s=0,t=0; for(uint i=0;i<8;i++){ uchar4 k=uchar4(q[g*8+i]); s+=dot(float4(k&15),x[g*16+i]); t+=dot(float4(k>>4),x[g*16+8+i]); } float4 e=g<2?a:c; S+=e[(g&1)*2]*s+e[(g&1)*2+1]*t; }
  acc+=float(h[0])*S-float(h[1])*(dot(ma,bs[0])+dot(mc,bs[1])); } return acc; }
inline float f5(P b,device const float4*x,device const float4*bs){ float acc=0; for(uint n=0;n<14;n++,b+=176,x+=64,bs+=2){ device const half*h=(device const half*)b; float4 a,c,ma,mc; esc(b+4,a,c,ma,mc); P4 H=(P4)(b+16); P4 q=(P4)(b+48); float S=0;
  for(uint g=0;g<4;g++){ float s=0,t=0; for(uint i=0;i<8;i++){ uchar4 k=uchar4(q[g*8+i]),u=uchar4(H[i])>>(2*g); s+=dot(float4((k&15)|((u&1)<<4)),x[g*16+i]); t+=dot(float4((k>>4)|((u&2)<<3)),x[g*16+8+i]); } float4 e=g<2?a:c; S+=e[(g&1)*2]*s+e[(g&1)*2+1]*t; }
  acc+=float(h[0])*S-float(h[1])*(dot(ma,bs[0])+dot(mc,bs[1])); } return acc; }
inline float f6(P b,device const float4*x){ float acc=0; for(uint n=0;n<14;n++,b+=210,x+=64){ P e=b+192; float S=0;
  for(uint g=0;g<2;g++){ P q=b+64*g; P H=b+128+32*g; device const float4*y=x+32*g; float4 s0=0,s1=0;
   for(uint j=0;j<4;j++){ float a=0,c=0; uint o=j&1; for(uint i=0;i<4;i++){ uint z=o*4+i; uchar4 u=u4(H,z); uchar4 k=u4(q,z),l=u4(q,8+z); if(j<2){ a+=dot(float4((k&15)|((u&3)<<4))-32.f,y[z]); c+=dot(float4((l&15)|((u&12)<<2))-32.f,y[8+z]); } else { a+=dot(float4((k>>4)|(u&48))-32.f,y[16+z]); c+=dot(float4((l>>4)|((u&192)>>2))-32.f,y[24+z]); } }
    if(j<2){ s0[o]=a; s0[2+o]=c; } else { s1[o]=a; s1[2+o]=c; } }
   S+=dot(c4(e,2*g),s0)+dot(c4(e,2*g+1),s1); }
  acc+=float(*(device const half*)(b+208))*S; } return acc; }
// ---- 16 entradas: x traspuesta, cada peso se descodifica una vez
typedef float4x4 M;
inline M g4(P b,device const M*x,device const M*bs){ M acc(0.f); for(uint n=0;n<14;n++,b+=144,x+=256,bs+=8){ device const half*h=(device const half*)b; float d=h[0],m=h[1]; float4 a,c,ma,mc; esc(b+4,a,c,ma,mc);
  for(uint g=0;g<4;g++){ M s(0.f),t(0.f); for(uint i=0;i<32;i++){ uchar k=b[16+g*32+i]; s+=x[g*64+i]*float(k&15); t+=x[g*64+32+i]*float(k>>4); } float4 e=g<2?a:c,f=g<2?ma:mc; uint o=(g&1)*2; acc+=s*(d*e[o])+t*(d*e[o+1])-bs[2*g]*(m*f[o])-bs[2*g+1]*(m*f[o+1]); } } return acc; }
inline M g5(P b,device const M*x,device const M*bs){ M acc(0.f); for(uint n=0;n<14;n++,b+=176,x+=256,bs+=8){ device const half*h=(device const half*)b; float d=h[0],m=h[1]; float4 a,c,ma,mc; esc(b+4,a,c,ma,mc);
  for(uint g=0;g<4;g++){ M s(0.f),t(0.f); for(uint i=0;i<32;i++){ uchar k=b[48+g*32+i],u=b[16+i]>>(2*g); s+=x[g*64+i]*float((k&15)|((u&1)<<4)); t+=x[g*64+32+i]*float((k>>4)|((u&2)<<3)); } float4 e=g<2?a:c,f=g<2?ma:mc; uint o=(g&1)*2; acc+=s*(d*e[o])+t*(d*e[o+1])-bs[2*g]*(m*f[o])-bs[2*g+1]*(m*f[o+1]); } } return acc; }
inline M g6(P b,device const M*x){ M acc(0.f); for(uint n=0;n<14;n++,b+=210,x+=256){ device const char*e=(device const char*)(b+192); float d=*(device const half*)(b+208);
  for(uint g=0;g<2;g++)for(uint o=0;o<2;o++){ M s(0.f),t(0.f),v(0.f),w(0.f); device const M*y=x+128*g+16*o; for(uint i=0;i<16;i++){ uint z=64*g+16*o+i; uchar k=b[z],l=b[z+32],u=b[128+32*g+16*o+i]; s+=y[i]*(float((k&15)|((u&3)<<4))-32.f); t+=y[32+i]*(float((l&15)|((u&12)<<2))-32.f); v+=y[64+i]*(float((k>>4)|(u&48))-32.f); w+=y[96+i]*(float((l>>4)|((u&192)>>2))-32.f); }
   uint q=8*g+o; acc+=s*(d*float(e[q]))+t*(d*float(e[q+2]))+v*(d*float(e[q+4]))+w*(d*float(e[q+6])); } } return acc; }
#define SAL(r) for(uint b=0;b<16;b++) out[b*152064u+(r)]=a[b>>2][b&3];
#define ARG1 device float*out[[buffer(0)]],device const float4*x[[buffer(1)]],device const float4*bs[[buffer(2)]],P d[[buffer(3)]]
#define ARGM device float*out[[buffer(0)]],device const M*x[[buffer(1)]],device const M*bs[[buffer(2)]],P d[[buffer(3)]]
#define TAB device const uint2*t[[buffer(4)]],uint i[[thread_position_in_grid]]
#define POS uint r[[thread_position_in_grid]]
kernel void q5_1(ARG1,POS){ out[r]=f5(d+r*2464u,x,bs); }
kernel void q6_1(ARG1,POS){ out[r]=f6(d+r*2940u,x); }
kernel void q5_16(ARGM,POS){ M a=g5(d+r*2464u,x,bs); SAL(r) }
kernel void q6_16(ARGM,POS){ M a=g6(d+r*2940u,x); SAL(r) }
// mezcla, dos pasadas: t[i] = (fila, desplazamiento)
kernel void m4_1(ARG1,TAB){ out[t[i].x]=f4(d+t[i].y,x,bs); }
kernel void m6_1(ARG1,TAB){ out[t[i].x]=f6(d+t[i].y,x); }
kernel void m4_16(ARGM,TAB){ M a=g4(d+t[i].y,x,bs); SAL(t[i].x) }
kernel void m6_16(ARGM,TAB){ M a=g6(d+t[i].y,x); SAL(t[i].x) }
// mezcla, un if por fila: bit 0 del desplazamiento = Q6_K
kernel void r_1(ARG1,device const uint*t[[buffer(4)]],POS){ uint o=t[r]; out[r]=o&1u?f6(d+(o&~1u),x):f4(d+o,x,bs); }
kernel void r_16(ARGM,device const uint*t[[buffer(4)]],POS){ uint o=t[r]; M a; if(o&1u) a=g6(d+(o&~1u),x); else a=g4(d+o,x,bs); SAL(r) }
