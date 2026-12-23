#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <cstring>
constexpr int D=512,T=64,G=8,L=16,F=64;
static float up(double x){float y=float(x);return double(y)<x?std::nextafter(y,INFINITY):y;}
static float down(double x){float y=float(x);return double(y)>x?std::nextafter(y,-INFINITY):y;}
struct alignas(64) Leaf{
 float hi[L],lo[L],scale[L],err[L],qn[L];int q2[L],id[L];
 int sq[G][L];
};
struct Family{float hi=-INFINITY,lo=INFINITY,r[G]={},rall=0,joint[3]={-INFINITY,-INFINITY,-INFINITY},mn=INFINITY;};
struct Index{
 const float* original;int n,bits;float u[D],m[D];
 std::vector<Leaf> leaf;std::vector<uint8_t> code;std::vector<Family> fam;
 std::vector<int> seed;
 double maxa=0,maxhi=0,maxscale=0,maxqn=0,maxerr=0,maxr=0,avg[G]={};
 Index(int n_,const float*w,const float*axis,const float*mean,const int*ids,const float*orig,int bits_):original(orig),n(n_),bits(bits_),leaf((n-64)/L),code(size_t(n-64)*D*bits/8),fam((n-64+F-1)/F){
  std::copy_n(axis,D,u);std::copy_n(mean,D,m);
  for(int j=0;j<64;j++)seed.push_back(ids[j]);
  for(int j=64;j<n;j++){
   int i=ids[j],p=j-64,b=p/L,k=p%L;auto &l=leaf[b];auto &f=fam[p/F];
   const float* row=w+size_t(i)*D;
   double h=0,a0=0;
   for(int t=0;t<D;t++){h+=double(row[t])*u[t];a0+=(double(row[t])-m[t])*u[t];}
   float a=float(a0);maxa=std::max(maxa,std::abs(double(a)));
   l.hi[k]=up(h+0x1p-30);l.lo[k]=down(h-0x1p-30);l.id[k]=i;
   maxhi=std::max(maxhi,std::max(std::abs(double(l.hi[k])),std::abs(double(l.lo[k]))));f.hi=std::max(f.hi,l.hi[k]);f.lo=std::min(f.lo,l.lo[k]);
   double r2=0,e2=0,peak=0,R[D];
   for(int t=0;t<D;t++){R[t]=double(row[t])-m[t]-double(a)*u[t];r2+=R[t]*R[t];peak=std::max(peak,std::abs(R[t]));}
   float s=bits==8?float(peak/127):float(std::sqrt(r2)*(.17/std::sqrt(double(D))));
   l.scale[k]=s;int q2=0;
   for(int g=0;g<G;g++){
    int ss=0;double rr=0;
    for(int t=0;t<T;t++){
     double r=R[g*T+t];rr+=r*r;int q;
     auto c=code.data()+(size_t(b)*D+g*T)*L*bits/8;
     if(bits==8){q=s?int(std::clamp(std::nearbyint(r/s),-127.,127.)):0;c[(t/4)*64+4*k+t%4]=q+128;}
     else{int nib=s?int(std::clamp(std::floor(r/(2.*s))+8.,0.,15.)):8;q=2*nib-15;auto &a=c[(t/8)*64+4*k+t%4];if(t%8<4)a=nib;else a|=nib<<4;}
     ss+=q*q;double e=r-double(s)*q;e2+=e*e;
    }
    l.sq[g][k]=ss;q2+=ss;float r=up(std::sqrt(rr)*(1+0x1p-40)+0x1p-24);f.r[g]=std::max(f.r[g],r);avg[g]+=r;
   }
   l.q2[k]=q2;l.err[k]=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);l.qn[k]=up(double(s)*std::sqrt(double(q2))*(1+0x1p-40)+0x1p-24);
   maxscale=std::max(maxscale,double(s));maxerr=std::max(maxerr,double(l.err[k]));maxqn=std::max(maxqn,double(l.qn[k]));
   float rr=up(std::sqrt(r2)*(1+0x1p-40)+0x1p-24);f.rall=std::max(f.rall,rr);f.mn=std::min(f.mn,rr);maxr=std::max(maxr,double(rr));
   for(int c=0;c<3;c++)f.joint[c]=std::max(f.joint[c],up(double(l.hi[k])+(c+1)*.125*rr+0x1p-30));
  }
 }
};
extern "C" int environment(){return xi::Top::environment_ok();}
extern "C" Index* build(int n,const float*w,const float*u,const float*m,const int*ids,const float*orig,int bits){
 if(!environment()||n<64||n%16||(bits!=4&&bits!=8))return nullptr;return new Index(n,w,u,m,ids,orig,bits);
}
extern "C" void release(Index*p){delete p;}
template<int bits> static inline __m512i dot(const uint8_t*c,const int8_t*z,int sum){
 auto acc=_mm512_setzero_si512();
 if constexpr(bits==8){
  for(int j=0;j<T/4;j++){uint32_t x;std::memcpy(&x,z+4*j,4);acc=_mm512_dpbusd_epi32(acc,_mm512_loadu_si512(c+64*j),_mm512_set1_epi32(x));}
  return _mm512_sub_epi32(acc,_mm512_set1_epi32(128*sum));
 }else{
  auto mask=_mm512_set1_epi8(15);
  for(int j=0;j<T/8;j++){uint32_t x,y;std::memcpy(&x,z+8*j,4);std::memcpy(&y,z+8*j+4,4);auto q=_mm512_loadu_si512(c+64*j);
   acc=_mm512_dpbusd_epi32(acc,_mm512_and_si512(q,mask),_mm512_set1_epi32(x));
   acc=_mm512_dpbusd_epi32(acc,_mm512_and_si512(_mm512_srli_epi16(q,4),mask),_mm512_set1_epi32(y));
  }
  return _mm512_sub_epi32(_mm512_slli_epi32(acc,1),_mm512_set1_epi32(15*sum));
 }
}
template<int bits> int run(const Index*p,const float*x,const float*raw,int*out,int mode,double extra,double factor){
 xi::Top top;
 if(mode==2){for(int i=0;i<p->n;i++)top.add(i,p->original+size_t(i)*D,raw);out[15]=p->n;}
 else{
 double h0=0;for(int j=0;j<D;j++){if(!std::isfinite(x[j])||std::abs(x[j])>1024)return -2;h0+=double(x[j])*p->u[j];}
 float h=float(h0);if(std::abs(h)>1024)return -2;
 double V[D],off=0,ud=0,mx=0;
 for(int j=0;j<D;j++){V[j]=double(x[j])-double(h)*p->u[j];off+=V[j]*p->m[j];ud+=V[j]*p->u[j];mx=std::max(mx,std::abs(V[j]));}
 off+=p->maxa*(std::abs(ud)+0x1p-18)+0x1p-18;
 float offset=up(off),step=float(mx?mx/127:1);if(step==0)step=1;
 int8_t z[D];int sum[G]={},zz[G]={},ord[G]={0,1,2,3,4,5,6,7};float norms[G];double n2=0,e2=0;
 for(int g=0;g<G;g++){double v2=0;for(int t=0;t<T;t++){int j=g*T+t;double v=V[j];int q=int(std::clamp(std::nearbyint(v/step),-127.,127.));z[j]=q;sum[g]+=q;zz[g]+=q*q;v2+=v*v;double e=v-double(step)*q;e2+=e*e;}n2+=v2;norms[g]=up(std::sqrt(v2)*(1+0x1p-40)+0x1p-24);}
 float norm=up(std::sqrt(n2)*(1+0x1p-40)+0x1p-24),err=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);
 if(mode==0||mode==4)std::sort(ord,ord+G,[&](int a,int b){return double(zz[a])*p->avg[a]*p->avg[a]>double(zz[b])*p->avg[b]*p->avg[b];});
 int tail[G+1]={};for(int j=G-1;j>=0;j--)tail[j]=tail[j+1]+zz[ord[j]];
 float tails[G+1];for(int j=0;j<=G;j++)tails[j]=up(std::sqrt(double(tail[j])));
 double mag=std::abs(double(offset))+std::abs(double(h))*p->maxhi+p->maxr*norm+p->maxerr*norm+p->maxqn*err+2.*D*127*(bits==8?127:15)*std::abs(double(step))*p->maxscale+1;
 float margin=up(mag*0x1p-17+0x1p-20+extra);
 for(int i:p->seed)top.add(i,p->original+size_t(i)*D,raw);
 int cnt[G]={},full=64,families=0,metas=0,opened=0,early=0;
 for(size_t f=0;f<p->fam.size();f++){
  families++;const auto&a=p->fam[f];double b=double(offset)+double(h)*(h<0?a.lo:a.hi),ub=b;
  for(int g=0;g<G;g++)ub+=double(a.r[g])*norms[g];
  ub=std::min(ub,b+double(a.rall)*norm);
  if(h>0)for(int c=0;c<3;c++){double d=double(norm)-double(h)*(c+1)*.125;ub=std::min(ub,double(offset)+double(h)*a.joint[c]+d*(d<0?a.mn:a.rall));}
  if(ub+margin<top.floor()/factor)continue;
  opened++;
  for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++){
   const auto &a=p->leaf[l];metas+=L;
   auto scale=_mm512_load_ps(a.scale);
   auto v=_mm512_add_ps(_mm512_set1_ps(offset+margin),_mm512_mul_ps(_mm512_set1_ps(h),_mm512_load_ps(h<0?a.lo:a.hi)));
   v=_mm512_add_ps(v,_mm512_mul_ps(_mm512_load_ps(a.err),_mm512_set1_ps(norm)));
   v=_mm512_add_ps(v,_mm512_mul_ps(_mm512_load_ps(a.qn),_mm512_set1_ps(err)));
   auto s=_mm512_mul_ps(scale,_mm512_set1_ps(step));
   auto rest=_mm512_load_si512(a.q2),acc=_mm512_setzero_si512();
   unsigned mask=0xffff;
   for(int j=0;j<G&&mask;j++){
    int g=ord[j];cnt[j]+=L;
    acc=_mm512_add_epi32(acc,dot<bits>(p->code.data()+(size_t(l)*D+g*T)*L*bits/8,z+g*T,sum[g]));
    if(mode==3&&j<G-1)continue;
    if(mode==3)rest=_mm512_setzero_si512();else rest=_mm512_sub_epi32(rest,_mm512_load_si512(a.sq[g]));
    auto upper=_mm512_add_ps(_mm512_cvtepi32_ps(acc),_mm512_mul_ps(_mm512_sqrt_ps(_mm512_cvtepi32_ps(rest)),_mm512_set1_ps(tails[j+1])));
    upper=_mm512_add_ps(v,_mm512_mul_ps(s,upper));
    mask&=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
    // Certified fallback: if one candidate remains, comparing it directly avoids
    // opening an entire SIMD tile for the rest. No correctness change.
    if(mode==4&&j<G-2&&__builtin_popcount(mask)==1){early++;break;}
   }
   while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int i=a.id[k];top.add(i,p->original+size_t(i)*D,raw);full++;}
  }
 }
 for(int j=0;j<G;j++)out[4+j]=cnt[j];
 out[12]=families;out[13]=metas;out[14]=opened;out[15]=full;out[16]=early;
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();return 0;
}
extern "C" int ask(const Index*p,const float*x,const float*raw,int*out,int mode,double extra,double factor){
 if(!environment())return -1;return p->bits==8?run<8>(p,x,raw,out,mode,extra,factor):run<4>(p,x,raw,out,mode,extra,factor);
}
