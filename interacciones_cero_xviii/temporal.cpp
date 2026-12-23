#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <cstring>
constexpr int D=512,L=16,F=64;
static float up(double x){float y=float(x);return double(y)<x?std::nextafter(y,INFINITY):y;}
static float down(double x){float y=float(x);return double(y)>x?std::nextafter(y,-INFINITY):y;}
struct alignas(64) Leaf{float hi[L],lo[L],s[L],err0[L],norm0[L],err1[L],norm1[L];int id[L];};
struct Family{float hi=-INFINITY,lo=INFINITY,r=0,mn=INFINITY,joint[3]={-INFINITY,-INFINITY,-INFINITY},sub[4]={};};
struct Index{
 const float* original;int n;float u[D],m[D];
 std::vector<Leaf> leaf;std::vector<uint8_t> high,low;std::vector<Family> fam;
 std::vector<int> seed;std::vector<double> history;float previous[D]={};double prevh=0;bool valid=false;
 double maxa=0,maxhi=0,maxscale=0,maxqn=0,maxerr=0,maxr=0;
 Index(int n_,const float*w,const float*axis,const float*mean,const int*ids,const float*orig):original(orig),n(n_),leaf((n-64)/L),high(size_t(n-64)*D/2),low(high.size()),fam((n-64+F-1)/F),history(fam.size(),INFINITY){
  std::copy_n(axis,D,u);std::copy_n(mean,D,m);
  for(int j=0;j<64;j++)seed.push_back(ids[j]);
  for(int j=64;j<n;j++){
   int i=ids[j],p=j-64,b=p/L,k=p%L;auto &l=leaf[b];auto &f=fam[p/F];const float* row=w+size_t(i)*D;
   double h=0,a0=0;
   for(int t=0;t<D;t++){h+=double(row[t])*u[t];a0+=(double(row[t])-m[t])*u[t];}
   float a=float(a0);maxa=std::max(maxa,std::abs(double(a)));
   l.hi[k]=up(h+0x1p-30);l.lo[k]=down(h-0x1p-30);l.id[k]=i;
   maxhi=std::max(maxhi,std::max(std::abs(double(l.hi[k])),std::abs(double(l.lo[k]))));f.hi=std::max(f.hi,l.hi[k]);f.lo=std::min(f.lo,l.lo[k]);
   double r2=0,e0=0,e1=0,peak=0,R[D],sub[4]={};int q0n=0,q1n=0;
   for(int t=0;t<D;t++){R[t]=double(row[t])-m[t]-double(a)*u[t];r2+=R[t]*R[t];sub[t/128]+=R[t]*R[t];peak=std::max(peak,std::abs(R[t]));}
   float s=float(peak/127);l.s[k]=s;
   for(int t=0;t<D;t++){
    double r=R[t];int q=s?int(std::clamp(std::nearbyint(r/s),-127.,127.)):0;
    int a=(q+128)>>4,c=(q+128)&15,q0=16*a-120;
    size_t off=size_t(b)*D*L/2+(t/8)*64+4*k+t%4;
    if(t%8<4){high[off]=a;low[off]=c;}else{high[off]|=a<<4;low[off]|=c<<4;}
    double x=r-double(s)*q0,y=r-double(s)*q;e0+=x*x;e1+=y*y;q0n+=q0*q0;q1n+=q*q;
   }
   l.err0[k]=up(std::sqrt(e0)*(1+0x1p-40)+0x1p-24);l.err1[k]=up(std::sqrt(e1)*(1+0x1p-40)+0x1p-24);
   l.norm0[k]=up(double(s)*std::sqrt(double(q0n))*(1+0x1p-40)+0x1p-24);l.norm1[k]=up(double(s)*std::sqrt(double(q1n))*(1+0x1p-40)+0x1p-24);
   maxscale=std::max(maxscale,double(s));maxerr=std::max({maxerr,double(l.err0[k]),double(l.err1[k])});maxqn=std::max({maxqn,double(l.norm0[k]),double(l.norm1[k])});
   float rr=up(std::sqrt(r2)*(1+0x1p-40)+0x1p-24);f.r=std::max(f.r,rr);f.mn=std::min(f.mn,rr);maxr=std::max(maxr,double(rr));
   for(int g=0;g<4;g++)f.sub[g]=std::max(f.sub[g],up(std::sqrt(sub[g])*(1+0x1p-40)+0x1p-24));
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
 double alpha=0,deltaoff=0,dnorm[4]={};bool reuse=mode==5&&p->valid&&factor==1&&extra==0&&p->prevh!=0;
 if(reuse){
   alpha=double(h)/p->prevh;reuse=alpha>=.5&&alpha<=2;
   if(reuse){double ud=0,n2[4]={};for(int j=0;j<D;j++){double d=double(x[j])-alpha*p->previous[j];deltaoff+=d*p->m[j];ud+=d*p->u[j];n2[j/128]+=d*d;}
    deltaoff+=p->maxa*(std::abs(ud)+0x1p-18)+0x1p-18;
    for(int g=0;g<4;g++)dnorm[g]=std::sqrt(n2[g])*(1+0x1p-40)+0x1p-24;
   }
 }
 int saved=0;
 for(int i:p->seed)top.add(i,p->original+size_t(i)*D,raw);
 int first=0,second=0,full=64,families=0,metas=0,opened=0,early=0;
 for(size_t f=0;f<p->fam.size();f++){
  families++;const auto&a=p->fam[f];double b=double(offset)+double(h)*(h<0?a.lo:a.hi),ub=b;
  for(int g=0;g<4;g++)ub+=double(a.sub[g])*norms[g];ub=std::min(ub,b+double(a.r)*norm);
  if(h>0)for(int c=0;c<3;c++){double d=double(norm)-double(h)*(c+1)*.125;ub=std::min(ub,double(offset)+double(h)*a.joint[c]+d*(d<0?a.mn:a.r));}
  ub+=margin;
  if(reuse){
    double t=alpha*p->history[f]+deltaoff,mag=std::abs(alpha*p->history[f])+std::abs(deltaoff)+1;
    for(int g=0;g<4;g++){double a2=double(a.sub[g])*dnorm[g];t+=a2;mag+=a2;}
    t+=mag*0x1p-40;
    if(t<ub){if(t<top.floor()/factor&&ub>=top.floor()/factor)saved++;ub=t;}
  }
  if(ub<top.floor()/factor){p->history[f]=ub;continue;}opened++;
  double newupper=-INFINITY;
  for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++){
   const auto &a=p->leaf[l];metas+=L;first+=L;
   auto scale=_mm512_mul_ps(_mm512_load_ps(a.s),_mm512_set1_ps(step));
   auto v=_mm512_add_ps(_mm512_set1_ps(offset+margin),_mm512_mul_ps(_mm512_set1_ps(h),_mm512_load_ps(h<0?a.lo:a.hi)));
   auto eval=[&](auto q,const float*e,const float*n){auto r=_mm512_add_ps(v,_mm512_mul_ps(scale,_mm512_cvtepi32_ps(q)));r=_mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(e),_mm512_set1_ps(norm)));return _mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(n),_mm512_set1_ps(err)));};
   auto q=_mm512_sub_epi32(_mm512_slli_epi32(dot(p->high.data()+l*D*L/2,zz),4),_mm512_set1_epi32(120*sum));
   auto upper=eval(q,a.err0,a.norm0);
   unsigned mask=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
   // One plane costs 4096 bytes; exact compare of <=2 rows costs <=4096.
   // Choose direct for those blocks only in mode 0. This is a byte bound, not a latency bound.
   if(mask&&(mode==1||mode==5||__builtin_popcount(mask)>2)){
    second+=L;
    q=_mm512_add_epi32(q,_mm512_sub_epi32(dot(p->low.data()+l*D*L/2,zz),_mm512_set1_epi32(8*sum)));
    upper=_mm512_min_ps(upper,eval(q,a.err1,a.norm1));
    mask&=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor()/factor)),_CMP_GE_OQ);
   }else if(mask)early++;
   newupper=std::max(newupper,double(_mm512_reduce_max_ps(upper)));
   while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int i=a.id[k];top.add(i,p->original+size_t(i)*D,raw);full++;}
  }
  p->history[f]=std::min(ub,newupper);
 }
 if(mode==5&&factor==1&&extra==0){std::copy_n(x,D,p->previous);p->prevh=h;p->valid=true;}else p->valid=false;
 out[11]=saved;out[4]=first;out[5]=second;out[6]=full;out[7]=families;out[8]=metas;out[9]=opened;out[10]=early;
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();return 0;
}
