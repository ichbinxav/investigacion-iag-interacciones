#include "entropy.cc"
#include <cmath>
// Standalone E8 dot product for little-endian RA41, precision 14, one table.
// No full array of weights or symbols is materialized.
extern "C" int run(const unsigned char* ptr,size_t size,const float* input,float* output,int m,int d) noexcept{
try{
 check(d>0&&d%8==0&&m>0&&size>size_t(4+2*(m+d)+30));
 Reader r{ptr,ptr+size};check(!r.get(4));auto col=(const _Float16*)r.p;
 r.p+=2*d;auto gain=(const _Float16*)r.p;r.p+=2*m;
 check(r.get(4)==0x31344152&&r.get(1)==14&&r.get(1)==1&&r.get(8)==size_t(m)*d);
 std::vector<float> z(d);
 for(int j=0;j<d;j++)z[j]=input[j]/float(col[j]);
 constexpr int total=16384;
 std::vector<Symbol> t(total);
 U h=r.get(2),n=h&32767;bool sparse=h>>15;int v=sparse?0:r.s16()-1;U sum=0;
 for(U j=0;j<n;j++){
    v=sparse?r.s16():v+1;
    U f=j+1==n?total-sum:r.get(2);check(sum+f<=total);
    std::fill_n(t.data()+sum,f,Symbol{f,sum,int16_t(v)});sum+=f;
 }
 check(sum==total&&r.end-r.p>=16);
 Reader end{r.end-16,r.end};r.end-=16;U lanes[4];for(auto& x:lanes)x=end.get(4);
 for(int i=0;i<m;i++){
   float acc=0;
   for(int j=0;j<d;j+=8){
     int q[8],par=0;
     for(int l=0;l<8;l++){
       U& x=lanes[l%4];U a=x&16383;auto s=t[a];q[l]=s.value;par^=s.value;
       x=s.f*(x>>14)+a-s.start;
       while(x<L){check(r.p<r.end);x=x*256+*r.p++;}
     }
     float shift=0.5f*(q[7]&1);q[7]^=par&1;
     for(int l=0;l<8;l++)acc+=(float(q[l])+shift)*z[j+l];
   }
   output[i]=acc*float(gain[i]);
 }
 for(auto x:lanes)check(x==L);
 check(r.p==r.end);return 1;
}catch(...){return 0;}
}
