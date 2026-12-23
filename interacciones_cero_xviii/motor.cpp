#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include <cstring>
// 16 simultaneous row products; 128 coordinates packed in 64 bytes per row.
constexpr int D=512,G=4,L=128,B=16,F=64;
struct alignas(64) Leaf{
 float hi[B],lo[B],radius[G][B],scale[G][B],err[G][B],qn[G][B];
 int id[B];
 alignas(64) uint8_t code[G][L/8][64];
};
struct Family{
 float hi=-INFINITY,lo=INFINITY,r[G]={},mn[G]={INFINITY,INFINITY,INFINITY,INFINITY};
 float axislo[8]={INFINITY,INFINITY,INFINITY,INFINITY,INFINITY,INFINITY,INFINITY,INFINITY},axishi[8]={-INFINITY,-INFINITY,-INFINITY,-INFINITY,-INFINITY,-INFINITY,-INFINITY,-INFINITY};float rem=0;
 float joint[3]={-INFINITY,-INFINITY,-INFINITY};
};
struct Index{
 const float* W;const float* original; int n;float u[D],m[D];double maxa=0,maxhi=0,maxr=0,maxerr=0,maxqn=0,maxscale=0,rmean[G]={};
 std::vector<Leaf> leaf;std::vector<Family> fam;
 std::vector<int> seed;
 Index(int n_,const float*w,const float*axis,const float*mean,const int*ids,const float*orig):W(w),original(orig),n(n_),leaf((n-64+B-1)/B),fam((n-64+F-1)/F){
  std::copy_n(axis,D,u);std::copy_n(mean,D,m);
  for(int j=0;j<64;j++)seed.push_back(ids[j]);
  for(int j=64;j<n;j++){
   int i=ids[j],p=j-64,b=p/B,k=p%B;auto &l=leaf[b];auto &f=fam[p/F];
   const float* w=W+size_t(i)*D;
   double h=0,a0=0;
   for(int t=0;t<D;t++){h+=double(w[t])*u[t];a0+=(double(w[t])-m[t])*u[t];}
   float a=float(a0);maxa=std::max(maxa,std::abs(double(a)));
   // |W|,|m|,|u|<=1, |a|<=1024; rounding margin proved in PRUEBA.md.
   l.hi[k]=up(h+0x1p-30);l.lo[k]=down(h-0x1p-30);l.id[k]=i;
   maxhi=std::max(maxhi,std::max(std::abs(double(l.hi[k])),std::abs(double(l.lo[k]))));
   f.hi=std::max(f.hi,l.hi[k]);f.lo=std::min(f.lo,l.lo[k]);
   for(int g=0;g<G;g++){
    double R[L],r2=0,e2=0,q2=0;
    for(int t=0;t<L;t++){int v=g*L+t;R[t]=double(w[v])-m[v]-double(a)*u[v];r2+=R[t]*R[t];}
    if(g==0){
      double rem=0;for(int t=0;t<L;t++){
        if(t<8){f.axislo[t]=std::min(f.axislo[t],down(R[t]-0x1p-38));f.axishi[t]=std::max(f.axishi[t],up(R[t]+0x1p-38));}
        else rem+=R[t]*R[t];
      }
      f.rem=std::max(f.rem,up(std::sqrt(rem)*(1+0x1p-40)+0x1p-24));
    }
    float s=float(std::sqrt(r2)*(.17/std::sqrt(double(L))));l.scale[g][k]=s;
    for(int t=0;t<L;t++){
     int nib=s?int(std::clamp(std::floor(R[t]/(2.*s))+8.,0.,15.)):8;
     int q=2*nib-15;double e=R[t]-double(s)*q;e2+=e*e;q2+=q*q;
     // four nibbles in low halves, next four in high halves of same bytes
     auto &v=l.code[g][t/8][4*k+t%4];if(t%8<4)v=nib;else v|=nib<<4;
    }
    l.radius[g][k]=up(std::sqrt(r2)*(1+0x1p-40)+0x1p-24);
    l.err[g][k]=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);
    l.qn[g][k]=up(double(s)*std::sqrt(q2)*(1+0x1p-40)+0x1p-24);
    maxr=std::max(maxr,double(l.radius[g][k]));maxerr=std::max(maxerr,double(l.err[g][k]));maxqn=std::max(maxqn,double(l.qn[g][k]));maxscale=std::max(maxscale,double(s));rmean[g]+=l.radius[g][k];
    f.r[g]=std::max(f.r[g],l.radius[g][k]);f.mn[g]=std::min(f.mn[g],l.radius[g][k]);
   }
   for(int c=0;c<3;c++){
     double v=l.hi[k];for(int g=0;g<G;g++)v+=(c+1)*.0625*l.radius[g][k];
     f.joint[c]=std::max(f.joint[c],up(v+0x1p-30));
   }
  }
 }
 static float up(double x){float y=float(x);return double(y)<x?std::nextafter(y,INFINITY):y;}
 static float down(double x){float y=float(x);return double(y)>x?std::nextafter(y,-INFINITY):y;}
};
extern "C" int environment(){return xi::Top::environment_ok();}
extern "C" Index* build(int n,const float*w,const float*u,const float*m,const int*ids,const float*orig){
 if(!environment()||n<64||n%16)return nullptr;return new Index(n,w,u,m,ids,orig);
}
extern "C" void release(Index*p){delete p;}
static inline __m512 eval(const Leaf&l,int g,const int8_t*z,int sum,float step,float e,float r){
 auto mask=_mm512_set1_epi8(15);auto acc=_mm512_setzero_si512();
 for(int j=0;j<L/8;j++){
  uint32_t v,w;std::memcpy(&v,z+8*j,4);std::memcpy(&w,z+8*j+4,4);
  auto code=_mm512_load_si512(l.code[g][j]);
  acc=_mm512_dpbusd_epi32(acc,_mm512_and_si512(code,mask),_mm512_set1_epi32(v));
  acc=_mm512_dpbusd_epi32(acc,_mm512_and_si512(_mm512_srli_epi16(code,4),mask),_mm512_set1_epi32(w));
 }
 acc=_mm512_sub_epi32(_mm512_slli_epi32(acc,1),_mm512_set1_epi32(15*sum));
 auto x=_mm512_mul_ps(_mm512_cvtepi32_ps(acc),_mm512_set1_ps(step));
 auto y=_mm512_mul_ps(x,_mm512_load_ps(l.scale[g]));
 y=_mm512_add_ps(y,_mm512_mul_ps(_mm512_load_ps(l.err[g]),_mm512_set1_ps(r)));
 return _mm512_add_ps(y,_mm512_mul_ps(_mm512_load_ps(l.qn[g]),_mm512_set1_ps(e)));
}
extern "C" int ask(const Index*p,const float*x,const float*raw,int*out,int mode,double extra,double factor){
 if(!environment())return -1;
 xi::Top top;
 if(mode==2){for(int i=0;i<p->n;i++)top.add(i,p->original+size_t(i)*D,raw);out[11]=p->n;goto done;}
 {
 double h0=0;for(int j=0;j<D;j++){if(!std::isfinite(x[j])||std::abs(x[j])>1024)return -2;h0+=double(x[j])*p->u[j];}
 float h=float(h0);
 if(std::abs(h)>1024)return -2;
 double V[D],off=0,ud=0;
 for(int j=0;j<D;j++){V[j]=double(x[j])-double(h)*p->u[j];off+=V[j]*p->m[j];ud+=V[j]*p->u[j];}
 // upper on offset, incl. error of dot and residual; separate scalar FP32 rounding margin.
 off+=p->maxa*(std::abs(ud)+0x1p-18)+0x1p-18;
 float offset=Index::up(off);
 float norm[G],err[G],step[G];int sum[G]={};int8_t z[D];int ord[G]={0,1,2,3};
 double total=0,tail0=0;for(int j=8;j<L;j++)tail0+=V[j]*V[j];tail0=std::sqrt(tail0)*(1+0x1p-40)+0x1p-24;
 for(int g=0;g<G;g++){
  double max=0,r2=0,e2=0;
  for(int t=0;t<L;t++){double v=V[g*L+t];max=std::max(max,std::abs(v));r2+=v*v;}
  step[g]=float(max==0?1:max/127);
  if(step[g]==0)step[g]=1;
  for(int t=0;t<L;t++){double v=V[g*L+t];int q=int(std::clamp(std::nearbyint(v/step[g]),-127.,127.));z[g*L+t]=q;sum[g]+=q;double e=v-double(step[g])*q;e2+=e*e;}
  norm[g]=Index::up(std::sqrt(r2)*(1+0x1p-40)+0x1p-24);
  err[g]=Index::up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);
  total+=norm[g];
 }
 // certificate for scalar FP32 operations: rounding depends on query, with
 // matrix-wide conservative maxima (stored radii/scale checked during build).
 // |a|<=1024, each residual <=1026. 128 coords => radius <11609;
 // qnorm <= 15*.17*radius and error <= radius+qnorm.
 // use actual global maxima to avoid an unnecessarily large margin.
 double maxhi=0,maxr=0,maxerr=0,maxqn=0,maxscale=0;
 // these are computed once in constructor in final version
 maxhi=p->maxhi;maxr=p->maxr;maxerr=p->maxerr;maxqn=p->maxqn;maxscale=p->maxscale;
 double mag=std::abs(double(offset))+std::abs(double(h))*maxhi+1;
 for(int g=0;g<G;g++)mag+=maxr*norm[g]+128.*15*127*std::abs(double(step[g]))*maxscale+maxerr*norm[g]+maxqn*err[g];
 const float margin=Index::up(mag*0x1p-17+0x1p-20+extra);
 // deterministic query-conditioned order: larger residual energy first
 if(mode==0)std::sort(ord,ord+G,[&](int a,int b){return norm[a]*p->rmean[a]>norm[b]*p->rmean[b];});
 for(int i:p->seed)top.add(i,p->original+size_t(i)*D,raw);
 int cnt[G]={},full=64,families=0,metas=0,opened=0;
 for(size_t f=0;f<p->fam.size();f++){
  families++;const auto& a=p->fam[f];
  double ub=double(offset)+double(h)*(h<0?a.lo:a.hi);
  for(int g=0;g<G;g++)ub+=double(a.r[g])*norm[g];
  double box=double(offset)+double(h)*(h<0?a.lo:a.hi)+a.rem*tail0;
  for(int j=0;j<8;j++)box+=V[j]*(V[j]<0?a.axislo[j]:a.axishi[j]);
  for(int g=1;g<G;g++)box+=double(a.r[g])*norm[g];
  ub=std::min(ub,box);
  if(h>0)for(int c=0;c<3;c++){
   double b=double(offset)+double(h)*a.joint[c];
   for(int g=0;g<G;g++){double d=double(norm[g])-double(h)*(c+1)*.0625;b+=d*(d<0?a.mn[g]:a.r[g]);}
   ub=std::min(ub,b);
  }
  if(ub+margin<(top.floor()/factor))continue;
  opened++;
  for(size_t b=f*4;b<std::min(f*4+4,p->leaf.size());b++){
   const auto &l=p->leaf[b];metas+=B;
   auto v=_mm512_add_ps(_mm512_set1_ps(offset+margin),_mm512_mul_ps(_mm512_set1_ps(h),_mm512_load_ps(h<0?l.lo:l.hi)));
   __m512 tail[G];for(int g=0;g<G;g++)tail[g]=_mm512_mul_ps(_mm512_load_ps(l.radius[g]),_mm512_set1_ps(norm[g]));
   auto bound=[&](int k){auto a=v;for(int j=k;j<G;j++)a=_mm512_add_ps(a,tail[ord[j]]);return a;};
   unsigned mask=_mm512_cmp_ps_mask(bound(0),_mm512_set1_ps(Index::down((top.floor()/factor))),_CMP_GE_OQ);
   for(int j=0;j<G&&mask;j++){
    int g=ord[j];cnt[j]+=B;
    v=_mm512_add_ps(v,eval(l,g,z+g*L,sum[g],step[g],err[g],norm[g]));
    mask&=_mm512_cmp_ps_mask(bound(j+1),_mm512_set1_ps(Index::down((top.floor()/factor))),_CMP_GE_OQ);
   }
   while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int i=l.id[k];top.add(i,p->original+size_t(i)*D,raw);full++;}
  }
 }
 for(int j=0;j<G;j++)out[4+j]=cnt[j];
 out[8]=families;out[9]=metas;out[10]=opened;out[11]=full;
 }
 done:for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();return 0;
}
