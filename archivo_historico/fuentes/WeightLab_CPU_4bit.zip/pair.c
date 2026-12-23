#include <stdint.h>
void pair(uint8_t*q,float*s,float*b,float*x,float*y){
float table[256][512];
for(int j=0;j<256;j++)for(int t=0;t<2;t++)for(int k=0;k<256;k++)table[j][256*t+k]=x[j*2]*b[t*16+k/16]+x[j*2+1]*b[t*16+k%16];
for(int i=0;i<2048;i++){
float z=0;
for(int a=0;a<4;a++){
int g=4*i+a,c=s[8192+g]?256:0;float r=0;
for(int j=0;j<64;j++)r+=table[a*64+j][c+q[g*64+j]];
z+=s[g]*r;}
y[i]=z;}}
