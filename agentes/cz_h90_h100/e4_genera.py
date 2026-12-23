"""Crea e4.cpp desde actual.cpp del autor: semilla nueva y modo 4 = consulta vectorial NEON valida para las 2^32 reglas."""
import sys
s=open(sys.argv[1]+'/actual.cpp').read();out=sys.argv[2]
def rep(a,b,c=1):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b)
rep('#include <bits/stdc++.h>','#include <arm_neon.h>\n#include <bits/stdc++.h>')
rep('1650000','7600000')
rep('inline H global(const Model&m,U x)','''inline H general(const Model&m,U x){
 static const int16_t sh[8]={0,-1,-2,-3,-4,-5,-6,-7};static const uint8_t w[16]={1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
 int16x8_t s=vld1q_s16(sh);
 uint8x16_t i=vuzp1q_u8(vreinterpretq_u8_u16(vshlq_u16(vdupq_n_u16(x),s)),vreinterpretq_u8_u16(vshlq_u16(vdupq_n_u16(x>>8),s)));
 uint8x16x2_t t={{vld1q_u8(m.tab),vld1q_u8(m.tab+16)}};
 uint8x16_t r=vandq_u8(vqtbl2q_u8(t,vandq_u8(i,vdupq_n_u8(31))),vld1q_u8(w));
 return vaddv_u8(vget_low_u8(r))|vaddv_u8(vget_high_u8(r))<<8;
}
inline H global(const Model&m,U x)''')
rep(' m.id=mode+29;int count',''' if(mode==4){for(int j=0;j<32;j++)m.tab[j]=(t>>j&1)?255:0;m.fn=general;return;}
 m.id=mode+29;int count''')
rep('Model models[4];','Model models[5];')
rep('for(int m=0;m<4;m++)fit','for(int m=0;m<5;m++)fit')
rep('modes={0,1,2,3}','modes={0,1,2,3,4}')
rep('met==3?bank.get():nullptr','met==3&&m<4?bank.get():nullptr')
s=s.replace('int main(){','''int main(){
 {mt19937 g(1);Model z;for(int q=0;q<300;q++){U t=q<30?truths[q]:g();fit(z,4,t);for(int i=0;i<20000;i++){U x=g()%N;assert(general(z,x)==oracle(t,x));}}cerr<<"general exacta en 300 reglas x 20000\\n";}''')
open(out,'w').write(s)
