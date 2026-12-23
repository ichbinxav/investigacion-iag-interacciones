#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <cstring>
constexpr int D=512,L=16,F=64,K=16;
static float up(double x){float y=float(x);return double(y)<x?std::nextafter(y,INFINITY):y;}
static float down(double x){float y=float(x);return double(y)>x?std::nextafter(y,-INFINITY):y;}
struct alignas(64) Leaf{float hi[L],lo[L],s[L],err0[L],norm0[L],err1[L],norm1[L],err2[L],norm2[L];int id[L];};
struct Family{float hi=-INFINITY,lo=INFINITY,r=0,mn=INFINITY,joint[3]={-INFINITY,-INFINITY,-INFINITY},sub[4]={};};
struct Index{
 const float* original;int n;float u[D],m[D];
 std::vector<Leaf> leaf;std::vector<uint8_t> high,low,coarse;std::vector<Family> fam;
 std::vector<int> seed;std::vector<double> history,leafhistory;
 float previous[K][D]={};double prevh[K]={};int cur=0,used=0;
 std::vector<double> nextfamily,nextleaf;
 std::vector<float> leafr;
 double maxa=0,maxhi=0,maxscale=0,maxqn=0,maxerr=0,maxr=0;
 Index(int n_,const float*w,const float*axis,const float*mean,const int*ids,const float*orig):original(orig),n(n_),leaf((n-64)/L),high(size_t(n-64)*D/2),low(high.size()),coarse(high.size()/2),fam((n-64+F-1)/F),history(K*fam.size(),INFINITY),leafhistory(K*leaf.size(),INFINITY),nextfamily(fam.size()),nextleaf(leaf.size()),leafr(leaf.size()*4){
  std::copy_n(axis,D,u);std::copy_n(mean,D,m);
  for(int j=0;j<64;j++)seed.push_back(ids[j]);
  for(int j=64;j<n;j++){
   int i=ids[j],p=j-64,b=p/L,k=p%L;auto &l=leaf[b];auto &f=fam[p/F];const float* row=w+size_t(i)*D;
   double h=0,a0=0;
   for(int t=0;t<D;t++){h+=double(row[t])*u[t];a0+=(double(row[t])-m[t])*u[t];}
   float a=float(a0);maxa=std::max(maxa,std::abs(double(a)));
   l.hi[k]=up(h+0x1p-30);l.lo[k]=down(h-0x1p-30);l.id[k]=i;
   maxhi=std::max(maxhi,std::max(std::abs(double(l.hi[k])),std::abs(double(l.lo[k]))));f.hi=std::max(f.hi,l.hi[k]);f.lo=std::min(f.lo,l.lo[k]);
   double r2=0,e0=0,e1=0,peak=0,R[D],sub[4]={},e2=0;int q0n=0,q1n=0,q2n=0;
   for(int t=0;t<D;t++){R[t]=double(row[t])-m[t]-double(a)*u[t];r2+=R[t]*R[t];sub[t/128]+=R[t]*R[t];peak=std::max(peak,std::abs(R[t]));}
   float s=float(peak/127);l.s[k]=s;
   for(int t=0;t<D;t++){
    double r=R[t];int q=s?int(std::clamp(std::nearbyint(r/s),-127.,127.)):0;
    int a=(q+128)>>4,c=(q+128)&15,q0=16*a-120;
    size_t off=size_t(b)*D*L/2+(t/8)*64+4*k+t%4;
    if(t%8<4){high[off]=a;low[off]=c;}else{high[off]|=a<<4;low[off]|=c<<4;}
    // Four nonuniform levels near the center, independent of the two finer planes.
    int sym=q<-30?0:q<0?1:q<30?2:3;
    int tab[4]={-48,-12,12,48};int q2=tab[sym];
    size_t off2=size_t(b)*D*L/4+(t/16)*64+4*k+t%4;
    if(t%16<4)coarse[off2]=sym;else coarse[off2]|=sym<<(2*((t%16)/4));
    double x=r-double(s)*q0,y=r-double(s)*q,z=r-double(s)*q2;e0+=x*x;e1+=y*y;e2+=z*z;q0n+=q0*q0;q1n+=q*q;q2n+=q2*q2;
   }
   l.err0[k]=up(std::sqrt(e0)*(1+0x1p-40)+0x1p-24);l.err1[k]=up(std::sqrt(e1)*(1+0x1p-40)+0x1p-24);
   l.norm0[k]=up(double(s)*std::sqrt(double(q0n))*(1+0x1p-40)+0x1p-24);l.norm1[k]=up(double(s)*std::sqrt(double(q1n))*(1+0x1p-40)+0x1p-24);
   l.err2[k]=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);l.norm2[k]=up(double(s)*std::sqrt(double(q2n))*(1+0x1p-40)+0x1p-24);
   maxscale=std::max(maxscale,double(s));maxerr=std::max({maxerr,double(l.err0[k]),double(l.err1[k]),double(l.err2[k])});maxqn=std::max({maxqn,double(l.norm0[k]),double(l.norm1[k]),double(l.norm2[k])});
   float rr=up(std::sqrt(r2)*(1+0x1p-40)+0x1p-24);f.r=std::max(f.r,rr);f.mn=std::min(f.mn,rr);maxr=std::max(maxr,double(rr));
   for(int g=0;g<4;g++){float r=up(std::sqrt(sub[g])*(1+0x1p-40)+0x1p-24);f.sub[g]=std::max(f.sub[g],r);leafr[4*b+g]=std::max(leafr[4*b+g],r);}
   for(int c=0;c<3;c++)f.joint[c]=std::max(f.joint[c],up(double(l.hi[k])+(c+1)*.125*rr+0x1p-30));
  }
 }
};
extern "C" int environment(){return xi::Top::environment_ok();}
extern "C" Index* build(int n,const float*w,const float*u,const float*m,const int*ids,const float*orig){if(!environment()||n<64||n%16)return nullptr;return new Index(n,w,u,m,ids,orig);}
extern "C" void release(Index*p){delete p;}
static inline __m512i dot(const uint8_t*c,const __m512i*z){
 auto mask=_mm512_set1_epi8(15);auto a=_mm512_setzero_si512(),b=a;
 for(int j=0;j<D/8;j++){auto q=_mm512_loadu_si512(c+64*j);
  a=_mm512_dpbusd_epi32(a,_mm512_and_si512(q,mask),z[j*2]);
  b=_mm512_dpbusd_epi32(b,_mm512_and_si512(_mm512_srli_epi16(q,4),mask),z[j*2+1]);
 }
 return _mm512_add_epi32(a,b);
}
static inline __m512i dot2(const uint8_t*c,const __m512i*z){
 auto mask=_mm512_set1_epi8(3);auto t=_mm512_setr_epi32(0xb08c7450,0,0,0,0xb08c7450,0,0,0,0xb08c7450,0,0,0,0xb08c7450,0,0,0);
 auto a=_mm512_setzero_si512(),b=a;
 for(int j=0;j<D/16;j++){
   auto q=_mm512_loadu_si512(c+j*64);
   a=_mm512_dpbusd_epi32(a,_mm512_shuffle_epi8(t,_mm512_and_si512(q,mask)),z[j*4]);
   b=_mm512_dpbusd_epi32(b,_mm512_shuffle_epi8(t,_mm512_and_si512(_mm512_srli_epi16(q,2),mask)),z[j*4+1]);
   a=_mm512_dpbusd_epi32(a,_mm512_shuffle_epi8(t,_mm512_and_si512(_mm512_srli_epi16(q,4),mask)),z[j*4+2]);
   b=_mm512_dpbusd_epi32(b,_mm512_shuffle_epi8(t,_mm512_and_si512(_mm512_srli_epi16(q,6),mask)),z[j*4+3]);
 }
 return _mm512_add_epi32(a,b);
}
extern "C" int ask(Index*p,const float*x,const float*raw,int*out,int mode,double extra,double factor){
 if(!environment())return -1;xi::Top top;
 if(mode==2){for(int i=0;i<p->n;i++)top.add(i,p->original+size_t(i)*D,raw);out[6]=p->n;}
 else{
 double h0=0;for(int j=0;j<D;j++){if(!std::isfinite(x[j])||std::abs(x[j])>1024)return -2;h0+=double(x[j])*p->u[j];}
 float h=float(h0);if(std::abs(h)>1024)return -2;
 double V[D],off=0,ud=0,mx=0;
 for(int j=0;j<D;j++){V[j]=double(x[j])-double(h)*p->u[j];off+=V[j]*p->m[j];ud+=V[j]*p->u[j];mx=std::max(mx,std::abs(V[j]));}
 off+=p->maxa*(std::abs(ud)+0x1p-18)+0x1p-18;
 float offset=up(off),step=float(mx?mx/127:1);if(step==0)step=1;
 alignas(64) int8_t z[D];int sum=0;double n2=0,e2=0,sub[4]={};
 for(int j=0;j<D;j++){double v=V[j];int q=int(std::clamp(std::nearbyint(v/step),-127.,127.));z[j]=q;sum+=q;n2+=v*v;sub[j/128]+=v*v;double e=v-double(step)*q;e2+=e*e;}
 alignas(64) __m512i zz[D/4];for(int j=0;j<D/4;j++){uint32_t t;std::memcpy(&t,z+4*j,4);zz[j]=_mm512_set1_epi32(t);}
 float norm=up(std::sqrt(n2)*(1+0x1p-40)+0x1p-24),err=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24),norms[4];for(int g=0;g<4;g++)norms[g]=up(std::sqrt(sub[g])*(1+0x1p-40)+0x1p-24);
 double mag=std::abs(double(offset))+std::abs(double(h))*p->maxhi+p->maxr*norm+p->maxerr*norm+p->maxqn*err+2.*D*127*127*std::abs(double(step))*p->maxscale+1;
 float margin=up((mag+extra)*0x1p-17+0x1p-20+extra);
 // Nearest references in the exact transport metric; scores are merely
 // used to choose which valid certificates to try. All histories are certified.
 struct Ref{int k;double alpha,off,n[4],dist;};
 std::vector<Ref> refs;
 bool cache=(mode==5||mode==6||mode==7||mode==8)&&factor==1&&extra==0;
 if(cache)for(int k=0;k<p->used;k++){
   if(p->prevh[k]==0)continue;
   Ref r{};r.k=k;r.alpha=double(h)/p->prevh[k];if(r.alpha<.5||r.alpha>2)continue;
   double ud=0,n2[4]={};for(int j=0;j<D;j++){double d=double(x[j])-r.alpha*p->previous[k][j];r.off+=d*p->m[j];ud+=d*p->u[j];n2[j/128]+=d*d;}
   r.off+=p->maxa*(std::abs(ud)+0x1p-18)+0x1p-18;
   for(int g=0;g<4;g++){r.n[g]=std::sqrt(n2[g])*(1+0x1p-40)+0x1p-24;r.dist+=r.n[g];}
   refs.push_back(r);
 }
 std::sort(refs.begin(),refs.end(),[](const Ref&a,const Ref&b){return a.dist<b.dist;});
 if(refs.size()>2)refs.resize(2);
 auto transport=[&](double prior,const Ref&r,const float*rad){
    double t=r.alpha*prior+r.off,mag=std::abs(r.alpha*prior)+std::abs(r.off)+1;
    for(int g=0;g<4;g++){double a2=double(rad[g])*r.n[g];t+=a2;mag+=a2;}
    return t+mag*0x1p-40;
 };
 int saved=0;
 for(int i:p->seed)top.add(i,p->original+size_t(i)*D,raw);
 int first=0,second=0,full=64,families=0,metas=0,opened=0,early=0,coarseread=0,leafsaved=0;
 for(size_t f=0;f<p->fam.size();f++){
  families++;const auto&a=p->fam[f];double b=double(offset)+double(h)*(h<0?a.lo:a.hi),ub=b;
  for(int g=0;g<4;g++)ub+=double(a.sub[g])*norms[g];ub=std::min(ub,b+double(a.r)*norm);
  if(h>0)for(int c=0;c<3;c++){double d=double(norm)-double(h)*(c+1)*.125;ub=std::min(ub,double(offset)+double(h)*a.joint[c]+d*(d<0?a.mn:a.r));}
  ub+=margin;
  double staticub=ub;
  for(const auto&r:refs)ub=std::min(ub,transport(p->history[r.k*p->fam.size()+f],r,a.sub));
  if(ub<top.floor()/factor){
    if(staticub>=top.floor()/factor)saved++;
    p->nextfamily[f]=ub;
    for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++)p->nextleaf[l]=ub;
    continue;
  }opened++;
  double newupper=-INFINITY;
  for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++){
   double lu=ub;
   if(mode==6||mode==8)for(const auto&r:refs)lu=std::min(lu,transport(p->leafhistory[r.k*p->leaf.size()+l],r,p->leafr.data()+4*l));
   if(lu<top.floor()/factor){leafsaved++;p->nextleaf[l]=lu;newupper=std::max(newupper,lu);continue;}
   const auto &a=p->leaf[l];metas+=L;
   auto scale=_mm512_mul_ps(_mm512_load_ps(a.s),_mm512_set1_ps(step));
   auto v=_mm512_add_ps(_mm512_set1_ps(offset+margin),_mm512_mul_ps(_mm512_set1_ps(h),_mm512_load_ps(h<0?a.lo:a.hi)));
   auto eval=[&](auto q,const float*e,const float*n){auto r=_mm512_add_ps(v,_mm512_mul_ps(scale,_mm512_cvtepi32_ps(q)));r=_mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(e),_mm512_set1_ps(norm)));return _mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(n),_mm512_set1_ps(err)));};
   auto upper=_mm512_set1_ps(INFINITY);unsigned mask=0xffff;
   if(mode==3||mode==7||mode==8){
     coarseread+=L;
     auto q2=_mm512_sub_epi32(dot2(p->coarse.data()+l*D*L/4,zz),_mm512_set1_epi32(128*sum));
     upper=eval(q2,a.err2,a.norm2);
     mask=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
     if(!mask){double b=std::min(lu,double(_mm512_reduce_max_ps(upper)));p->nextleaf[l]=b;newupper=std::max(newupper,b);continue;}
   }
   first+=L;
   auto q=_mm512_sub_epi32(_mm512_slli_epi32(dot(p->high.data()+l*D*L/2,zz),4),_mm512_set1_epi32(120*sum));
   upper=_mm512_min_ps(upper,eval(q,a.err0,a.norm0));
   mask&=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
   // One plane costs 4096 bytes; exact compare of <=2 rows costs <=4096.
   // Choose direct for those blocks only in mode 0. This is a byte bound, not a latency bound.
   if(mask&&(mode!=0||__builtin_popcount(mask)>2)){
    second+=L;
    q=_mm512_add_epi32(q,_mm512_sub_epi32(dot(p->low.data()+l*D*L/2,zz),_mm512_set1_epi32(8*sum)));
    upper=_mm512_min_ps(upper,eval(q,a.err1,a.norm1));
    mask&=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
   }else if(mask)early++;
   double b=std::min(lu,double(_mm512_reduce_max_ps(upper)));p->nextleaf[l]=b;newupper=std::max(newupper,b);
   while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int i=a.id[k];top.add(i,p->original+size_t(i)*D,raw);full++;}
  }
  p->nextfamily[f]=std::min(ub,newupper);
 }
 if(cache){
   int k=p->cur;std::copy_n(x,D,p->previous[k]);p->prevh[k]=h;
   std::copy(p->nextfamily.begin(),p->nextfamily.end(),p->history.begin()+k*p->fam.size());
   std::copy(p->nextleaf.begin(),p->nextleaf.end(),p->leafhistory.begin()+k*p->leaf.size());
   p->cur=(k+1)%K;p->used=std::min(K,p->used+1);
 }
 out[12]=coarseread;out[13]=leafsaved;
 out[11]=saved;out[4]=first;out[5]=second;out[6]=full;out[7]=families;out[8]=metas;out[9]=opened;out[10]=early;
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();return 0;
}
