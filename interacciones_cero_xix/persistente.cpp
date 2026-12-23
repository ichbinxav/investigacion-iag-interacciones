#include "../interacciones_cero_xi/exacto/top.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <array>
#include <deque>
#include <cstdio>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
#include <memory>
#include <stdexcept>
#include <cstdint>
#include <cstring>
constexpr int D=512,L=16,F=64,S=16,K=64;
struct Exception{uint16_t t;uint8_t lane;int8_t diff;};
static float up(double x){float y=float(x);return double(y)<x?std::nextafter(y,INFINITY):y;}
static float down(double x){float y=float(x);return double(y)>x?std::nextafter(y,-INFINITY):y;}
struct alignas(64) Leaf{float hi[L],lo[L],s[L],err0[L],norm0[L],norm1[L],rec[L];int id[L];};
struct Family{float hi=-INFINITY,lo=INFINITY,r=0,mn=INFINITY,joint[3]={-INFINITY,-INFINITY,-INFINITY},sub[4]={},rec=0;};
struct Index{
 int n=0;float u[D];void* mapping=nullptr;size_t mapsize=0;const uint8_t* mh=nullptr;const uint8_t* ml=nullptr;std::vector<Leaf> leaf;std::vector<uint8_t> high,low;
 std::vector<Family> fam;std::vector<std::vector<Exception>> exceptions;std::vector<float> rows,k;std::vector<int> pos,seed;
 std::vector<float> history,leafhistory;float previous[K][D]={},normalized[K][D]={};double prevh[K]={};int prevtop[K][3]={};int cur=0,used=0;
 std::vector<float> nextfamily,nextleaf,leafr,leafrec;
 double maxk=0,maxhi=0,maxscale=0,maxqn=0,maxerr=0,maxr=0,maxrec=0;
 Index()=default;
 ~Index(){if(mapping)munmap(mapping,mapsize);}
 const uint8_t* H()const{return mh?mh:high.data();}
 const uint8_t* B()const{return ml?ml:low.data();}
 Index(int n_,const int8_t*q,const float*rs,const float*ks,const float*axis,const int*ids):n(n_),leaf(n/L),high(size_t(n)*D/2),low(high.size()/2),fam((n+F-1)/F),exceptions(n/L),rows(rs,rs+n),k(ks,ks+n),pos(n),history(K*fam.size(),INFINITY),leafhistory(K*leaf.size(),INFINITY),nextfamily(fam.size()),nextleaf(leaf.size()),leafr(leaf.size()*4),leafrec(leaf.size()){
  std::copy_n(axis,D,u);double un2=0;for(int j=0;j<D;j++)un2+=double(u[j])*u[j];
  double un=std::sqrt(un2)*(1+0x1p-40)+0x1p-24;
  for(int j=0;j<S;j++)seed.push_back(ids[j]);
  for(int j=0;j<n;j++){
   int i=ids[j],b=j/L,lane=j%L;pos[i]=j;auto &l=leaf[b];auto &f=fam[j/F];const int8_t* a=q+size_t(i)*D;
   double s=double(rs[i])*.5,h=0,r2=0,e2=0,q0n=0,q1n=0,sub[4]={};
   for(int t=0;t<D;t++){
    int v=a[t],clip=std::clamp(v,-32,31),c=clip+32,hi=c>>2,lo=c&3,p0=4*hi-30;
    if(v!=clip)exceptions[b].push_back({uint16_t(t),uint8_t(lane),int8_t(v-clip)});
    size_t off=size_t(b)*D*L/2+(t/8)*64+4*lane+t%4;
    if(t%8<4)high[off]=hi;else high[off]|=hi<<4;
    size_t off2=size_t(b)*D*L/4+(t/16)*64+4*lane+t%4;
    if(t%16<4)low[off2]=lo;else low[off2]|=lo<<(2*((t%16)/4));
    double w0=s*v;h+=w0*u[t];r2+=w0*w0;sub[t/128]+=w0*w0;
    double d=s*(v-p0);e2+=d*d;q0n+=p0*p0;q1n+=v*v;
   }
   h+=double(ks[i])*un2;maxk=std::max(maxk,std::abs(double(ks[i])));
   l.hi[lane]=up(h+0x1p-25);l.lo[lane]=down(h-0x1p-25);l.id[lane]=i;
   maxhi=std::max(maxhi,std::max(std::abs(double(l.hi[lane])),std::abs(double(l.lo[lane]))));f.hi=std::max(f.hi,l.hi[lane]);f.lo=std::min(f.lo,l.lo[lane]);
   l.s[lane]=float(s);l.err0[lane]=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24);
   l.norm0[lane]=up(s*std::sqrt(q0n)*(1+0x1p-40)+0x1p-24);l.norm1[lane]=up(s*std::sqrt(q1n)*(1+0x1p-40)+0x1p-24);
   // Exact half-integer times binary16 is representable in binary32 in the domain.
   // W=fl(w0+fl(k*u)): bound the two binary32 rounding errors.
   double r=std::sqrt(r2)*(1+0x1p-40)+0x1p-24;
   l.rec[lane]=up((r+2*std::abs(double(ks[i]))*un)*0x1p-22+0x1p-100);
   f.rec=std::max(f.rec,l.rec[lane]);leafrec[b]=std::max(leafrec[b],l.rec[lane]);maxrec=std::max(maxrec,double(l.rec[lane]));
   maxscale=std::max(maxscale,s);maxerr=std::max(maxerr,double(l.err0[lane]));maxqn=std::max({maxqn,double(l.norm0[lane]),double(l.norm1[lane])});
   float rr=up(r);f.r=std::max(f.r,rr);f.mn=std::min(f.mn,rr);maxr=std::max(maxr,double(rr));
   for(int g=0;g<4;g++){float d=up(std::sqrt(sub[g])*(1+0x1p-40)+0x1p-24);f.sub[g]=std::max(f.sub[g],d);leafr[4*b+g]=std::max(leafr[4*b+g],d);}
   for(int c=0;c<3;c++)f.joint[c]=std::max(f.joint[c],up(double(l.hi[lane])+(c+1)*.125*rr+0x1p-25));
  }
 }
 void reconstruct(int i,float*w)const{
   int j=pos[i],b=j/L,k0=j%L;float r=rows[i]*.5f,kk=k[i];
   // 8 lanes at once. All arithmetic RN binary32, no contraction.
   auto mask=_mm_set1_epi8(15);auto mask2=_mm_set1_epi8(3);
   for(int t=0;t<D;t+=8){
     size_t off=size_t(b)*D*L/2+(t/8)*64+4*k0;
     size_t off2=size_t(b)*D*L/4+(t/16)*64+4*k0;
     uint32_t h,l;std::memcpy(&h,H()+off,4);std::memcpy(&l,B()+off2,4);
     auto a=_mm_cvtsi32_si128(h),c=_mm_cvtsi32_si128(l);
     auto hi=_mm_unpacklo_epi32(_mm_and_si128(a,mask),_mm_and_si128(_mm_srli_epi16(a,4),mask));
     if(t%16==8)c=_mm_srli_epi16(c,4);
     auto lo=_mm_unpacklo_epi32(_mm_and_si128(c,mask2),_mm_and_si128(_mm_srli_epi16(c,2),mask2));
     auto q=_mm256_sub_epi32(_mm256_add_epi32(_mm256_slli_epi32(_mm256_cvtepu8_epi32(hi),2),_mm256_cvtepu8_epi32(lo)),_mm256_set1_epi32(32));
     auto w0=_mm256_mul_ps(_mm256_cvtepi32_ps(q),_mm256_set1_ps(r));
     auto corr=_mm256_mul_ps(_mm256_set1_ps(kk),_mm256_loadu_ps(u+t));
     _mm256_storeu_ps(w+t,_mm256_add_ps(w0,corr));
   }
   for(auto e:exceptions[b])if(e.lane==k0){
     int t=e.t;size_t off=size_t(b)*D*L/2+(t/8)*64+4*k0+t%4;
     size_t off2=size_t(b)*D*L/4+(t/16)*64+4*k0+t%4;
     int q=4*((H()[off]>>(t%8>=4?4:0))&15)+((B()[off2]>>(2*((t%16)/4)))&3)-32+e.diff;
     float w0=float(q)*r;float corr=kk*u[t];w[t]=w0+corr;
   }
 }

};
extern "C" int environment(){return xi::Top::environment_ok();}
extern "C" Index* build(int n,const int8_t*q,const float*rs,const float*ks,const float*u,const int*ids){if(!environment()||n<16||n%16)return nullptr;return new Index(n,q,rs,ks,u,ids);}
extern "C" void release(Index*p){delete p;}
extern "C" void reconstruct(const Index*p,int i,float*w){p->reconstruct(i,w);}
static inline __m512i dot(const uint8_t*c,const __m512i*z){
 auto mask=_mm512_set1_epi8(15);auto a=_mm512_setzero_si512(),b=a;
 for(int j=0;j<D/8;j++){auto q=_mm512_loadu_si512(c+64*j);a=_mm512_dpbusd_epi32(a,_mm512_and_si512(q,mask),z[j*2]);b=_mm512_dpbusd_epi32(b,_mm512_and_si512(_mm512_srli_epi16(q,4),mask),z[j*2+1]);}
 return _mm512_add_epi32(a,b);
}
static inline __m512i dot2(const uint8_t*c,const __m512i*z){
 auto mask=_mm512_set1_epi8(3);auto a=_mm512_setzero_si512(),b=a;
 for(int j=0;j<D/16;j++){
   auto q=_mm512_loadu_si512(c+j*64);
   a=_mm512_dpbusd_epi32(a,_mm512_and_si512(q,mask),z[j*4]);
   b=_mm512_dpbusd_epi32(b,_mm512_and_si512(_mm512_srli_epi16(q,2),mask),z[j*4+1]);
   a=_mm512_dpbusd_epi32(a,_mm512_and_si512(_mm512_srli_epi16(q,4),mask),z[j*4+2]);
   b=_mm512_dpbusd_epi32(b,_mm512_and_si512(_mm512_srli_epi16(q,6),mask),z[j*4+3]);
 }
 return _mm512_add_epi32(a,b);
}
extern "C" uint64_t exceptions_count(const Index*p){uint64_t n=0;for(auto &a:p->exceptions)n+=a.size();return n;}
// A sidecar is generated from a trusted immutable checkpoint. It is not a
// portable interchange format: same ABI, little endian, float32 IEEE.
struct Header{char magic[8];uint64_t n,high,low;};
static void wr(FILE*f,const void*p,size_t n){if(n&&fwrite(p,1,n,f)!=n)throw std::runtime_error("write");}
static void rd(FILE*f,void*p,size_t n){if(n&&fread(p,1,n,f)!=n)throw std::runtime_error("read");}
template<class T> void wv(FILE*f,const std::vector<T>&v){wr(f,v.data(),v.size()*sizeof(T));}
template<class T> void rv(FILE*f,std::vector<T>&v,size_t n){v.resize(n);rd(f,v.data(),n*sizeof(T));}
extern "C" int save(const Index*p,const char*path){
 FILE*f=fopen(path,"wb");if(!f)return -1;
 try{
  Header h{{'I','C','1','9','P','2','0','1'},uint64_t(p->n),uint64_t(p->n)*D/2,uint64_t(p->n)*D/4};
  wr(f,&h,sizeof(h));wr(f,p->H(),h.high);wr(f,p->B(),h.low);
  wr(f,p->u,sizeof(p->u));double stats[]={p->maxk,p->maxhi,p->maxscale,p->maxqn,p->maxerr,p->maxr,p->maxrec};wr(f,stats,sizeof(stats));
  wv(f,p->leaf);wv(f,p->fam);wv(f,p->rows);wv(f,p->k);wv(f,p->pos);wv(f,p->seed);wv(f,p->leafr);wv(f,p->leafrec);
  for(auto &e:p->exceptions){uint64_t n=e.size();wr(f,&n,sizeof(n));wv(f,e);}
  if(fclose(f))return -1;return 0;
 }catch(...){fclose(f);return -1;}
}
extern "C" Index* load(const char*path){
 FILE*f=fopen(path,"rb");if(!f)return nullptr;
 try{
  Header h;rd(f,&h,sizeof(h));if(std::memcmp(h.magic,"IC19P201",8)||h.n<16||h.n%16||h.n>10000000||h.high!=h.n*D/2||h.low!=h.n*D/4)throw std::runtime_error("header");
  struct stat s;if(fstat(fileno(f),&s)||s.st_size<0||uint64_t(s.st_size)<sizeof(h)+h.high+h.low)throw std::runtime_error("size");
  auto p=std::make_unique<Index>();p->n=int(h.n);p->mapsize=s.st_size;
  p->mapping=mmap(nullptr,p->mapsize,PROT_READ,MAP_PRIVATE,fileno(f),0);
  if(p->mapping==MAP_FAILED){p->mapping=nullptr;throw std::runtime_error("map");}
  p->mh=static_cast<const uint8_t*>(p->mapping)+sizeof(h);p->ml=p->mh+h.high;
  if(fseeko(f,sizeof(h)+h.high+h.low,SEEK_SET))throw std::runtime_error("seek");
  rd(f,p->u,sizeof(p->u));double stats[7];rd(f,stats,sizeof(stats));p->maxk=stats[0];p->maxhi=stats[1];p->maxscale=stats[2];p->maxqn=stats[3];p->maxerr=stats[4];p->maxr=stats[5];p->maxrec=stats[6];
  size_t nl=h.n/L,nf=(h.n+F-1)/F;
  rv(f,p->leaf,nl);rv(f,p->fam,nf);rv(f,p->rows,h.n);rv(f,p->k,h.n);rv(f,p->pos,h.n);rv(f,p->seed,S);rv(f,p->leafr,nl*4);rv(f,p->leafrec,nl);
  p->exceptions.resize(nl);
  for(auto &e:p->exceptions){uint64_t n;rd(f,&n,sizeof(n));if(n>L*D)throw std::runtime_error("exceptions");rv(f,e,n);for(auto a:e)if(a.t>=D||a.lane>=L)throw std::runtime_error("exception index");}
  for(size_t i=0;i<h.n;i++){if(p->pos[i]<0||p->pos[i]>=p->n||p->leaf[p->pos[i]/L].id[p->pos[i]%L]!=int(i))throw std::runtime_error("pos");}
  for(int i:p->seed)if(i<0||i>=p->n)throw std::runtime_error("seed");
  p->history.assign(K*nf,INFINITY);p->leafhistory.assign(K*nl,INFINITY);p->nextfamily.resize(nf);p->nextleaf.resize(nl);
  fclose(f);return p.release();
 }catch(...){fclose(f);return nullptr;}
}
extern "C" int rows_count(const Index*p){return p->n;}
extern "C" uint64_t metadata_bytes(const Index*p){
 uint64_t b=p->leaf.capacity()*sizeof(Leaf)+p->fam.capacity()*sizeof(Family)+p->rows.capacity()*sizeof(float)+p->k.capacity()*sizeof(float)+p->pos.capacity()*sizeof(int)+p->seed.capacity()*sizeof(int)+p->leafr.capacity()*sizeof(float)+p->leafrec.capacity()*sizeof(float)+p->exceptions.capacity()*sizeof(std::vector<Exception>)+sizeof(Index);
 for(auto &e:p->exceptions)b+=e.capacity()*sizeof(Exception);
 return b;
}
extern "C" int ask(Index*p,const float*x,int*out,int mode){
 if(!environment())return -1;xi::Top top;
 double h0=0,xn2=0;for(int j=0;j<D;j++){if(!std::isfinite(x[j])||std::abs(x[j])>1024)return -2;h0+=double(x[j])*p->u[j];xn2+=double(x[j])*x[j];}
 float h=float(h0);if(std::abs(h)>1024)return -2;
 double V[D],ud=0,mx=0;for(int j=0;j<D;j++){V[j]=double(x[j])-double(h)*p->u[j];ud+=V[j]*p->u[j];mx=std::max(mx,std::abs(V[j]));}
 float offset=up(p->maxk*(std::abs(ud)+0x1p-18)+0x1p-18),step=float(mx?mx/127:1);if(step==0)step=1;
 alignas(64) int8_t z[D];int sum=0;double n2=0,e2=0,sub[4]={};
 for(int j=0;j<D;j++){double v=V[j];int q=int(std::clamp(std::nearbyint(v/step),-127.,127.));z[j]=q;sum+=q;n2+=v*v;sub[j/128]+=v*v;double e=v-double(step)*q;e2+=e*e;}
 alignas(64) __m512i zz[D/4];for(int j=0;j<D/4;j++){uint32_t t;std::memcpy(&t,z+4*j,4);zz[j]=_mm512_set1_epi32(t);}
 float norm=up(std::sqrt(n2)*(1+0x1p-40)+0x1p-24),err=up(std::sqrt(e2)*(1+0x1p-40)+0x1p-24),xnorm=up(std::sqrt(xn2)*(1+0x1p-40)+0x1p-24),norms[4];
 for(int g=0;g<4;g++)norms[g]=up(std::sqrt(sub[g])*(1+0x1p-40)+0x1p-24);
 double mag=std::abs(double(offset))+std::abs(double(h))*p->maxhi+p->maxr*norm+p->maxerr*norm+p->maxqn*err+p->maxrec*xnorm+2.*D*64*127*std::abs(double(step))*p->maxscale+1;
 float margin=up(mag*0x1p-17+0x1p-20);
 // Stable reconstructed row memory: reserve at most n (capacity only; no
 // initialization), then retain pointers required by the exact comparator.
 std::deque<std::array<float,D>> raw;
 std::vector<int> initial=p->seed;
 struct Ref{int k;double alpha,off,n[4],dist,xnorm;};
 std::vector<Ref> refs;
 if(mode>=5&&h!=0){
   float q[D];for(int j=0;j<D;j++)q[j]=float(double(x[j])/h);
   std::vector<std::pair<double,int>> near;
   for(int k=0;k<p->used;k++){
    double alpha=double(h)/p->prevh[k];if(p->prevh[k]==0||alpha<.5||alpha>2)continue;
    double d=0;for(int j=0;j<D;j++){double e=double(q[j])-p->normalized[k][j];d+=e*e;}near.push_back({d,k});
   }
   std::sort(near.begin(),near.end());if(near.size()>3)near.resize(3);
   for(auto [_,k]:near){
    Ref r{};r.k=k;r.alpha=double(h)/p->prevh[k];double ud=0,n2[4]={};
    for(int j=0;j<D;j++){double d=double(x[j])-r.alpha*p->previous[k][j];ud+=d*p->u[j];n2[j/128]+=d*d;}
    r.off=p->maxk*(std::abs(ud)+0x1p-18)+0x1p-18;
    double total=0;for(int g=0;g<4;g++){total+=n2[g];r.n[g]=std::sqrt(n2[g])*(1+0x1p-40)+0x1p-24;}
    r.xnorm=std::sqrt(total)*(1+0x1p-40)+0x1p-24;refs.push_back(r);
    for(int i:p->prevtop[k])if(std::find(initial.begin(),initial.end(),i)==initial.end())initial.push_back(i);
   }
 }
 auto add=[&](int i){raw.emplace_back();p->reconstruct(i,raw.back().data());top.add(i,raw.back().data(),x);};
 for(int i:initial)add(i);
 int first=0,second=0,full=initial.size(),families=0,metas=0,opened=0,early=0,saved=0,leafsaved=0;
 auto transport=[&](double prior,const Ref&r,const float*rad,float rec){
   double t=r.alpha*prior+r.off+double(rec)*r.xnorm,mag=std::abs(r.alpha*prior)+std::abs(r.off)+double(rec)*r.xnorm+1;
   for(int g=0;g<4;g++){double a2=double(rad[g])*r.n[g];t+=a2;mag+=a2;}return t+mag*0x1p-40;
 };
 for(size_t f=0;f<p->fam.size();f++){
  families++;const auto&a=p->fam[f];double b=double(offset)+double(h)*(h<0?a.lo:a.hi),ub=b;
  for(int g=0;g<4;g++)ub+=double(a.sub[g])*norms[g];ub=std::min(ub,b+double(a.r)*norm);
  if(h>0)for(int c=0;c<3;c++){double d=double(norm)-double(h)*(c+1)*.125;ub=std::min(ub,double(offset)+double(h)*a.joint[c]+d*(d<0?a.mn:a.r));}
  ub+=margin+double(a.rec)*xnorm;double staticub=ub;
  for(const auto&r:refs)ub=std::min(ub,transport(p->history[r.k*p->fam.size()+f],r,a.sub,a.rec));
  if(ub<top.floor()){if(staticub>=top.floor())saved++;p->nextfamily[f]=up(ub);for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++)p->nextleaf[l]=up(ub);continue;}
  opened++;double newupper=-INFINITY;
  for(size_t l=f*4;l<std::min(f*4+4,p->leaf.size());l++){
   double lu=ub;
   if(mode>=6)for(const auto&r:refs)lu=std::min(lu,transport(p->leafhistory[r.k*p->leaf.size()+l],r,p->leafr.data()+4*l,p->leafrec[l]));
   if(lu<top.floor()){leafsaved++;p->nextleaf[l]=up(lu);newupper=std::max(newupper,lu);continue;}
   const auto &a=p->leaf[l];metas+=L;first+=L;
   auto scale=_mm512_mul_ps(_mm512_load_ps(a.s),_mm512_set1_ps(step));
   auto v=_mm512_add_ps(_mm512_set1_ps(offset+margin),_mm512_mul_ps(_mm512_set1_ps(h),_mm512_load_ps(h<0?a.lo:a.hi)));
   v=_mm512_add_ps(v,_mm512_mul_ps(_mm512_load_ps(a.rec),_mm512_set1_ps(xnorm)));
   auto eval=[&](auto q,const float*e,const float*n){auto r=_mm512_add_ps(v,_mm512_mul_ps(scale,_mm512_cvtepi32_ps(q)));if(e)r=_mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(e),_mm512_set1_ps(norm)));return _mm512_add_ps(r,_mm512_mul_ps(_mm512_load_ps(n),_mm512_set1_ps(err)));};
   auto q=_mm512_sub_epi32(_mm512_slli_epi32(dot(p->H()+l*D*L/2,zz),2),_mm512_set1_epi32(30*sum));
   auto upper=eval(q,a.err0,a.norm0);unsigned mask=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor())),_CMP_GE_OQ);
   if(mask&&(mode!=0||__builtin_popcount(mask)>2)){
    second+=L;q=_mm512_add_epi32(q,_mm512_sub_epi32(dot2(p->B()+l*D*L/4,zz),_mm512_set1_epi32(2*sum)));
    if(!p->exceptions[l].empty()){
      alignas(64) int exc[L]={};for(auto e:p->exceptions[l])exc[e.lane]+=int(e.diff)*z[e.t];
      q=_mm512_add_epi32(q,_mm512_load_si512(exc));
    }
    upper=_mm512_min_ps(upper,eval(q,nullptr,a.norm1));mask&=_mm512_cmp_ps_mask(upper,_mm512_set1_ps(down(top.floor())),_CMP_GE_OQ);
   }else if(mask)early++;
   double b=std::min(lu,double(_mm512_reduce_max_ps(upper)));p->nextleaf[l]=up(b);newupper=std::max(newupper,b);
   while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int i=a.id[k];if(std::find(initial.begin(),initial.end(),i)==initial.end()){add(i);full++;}}
  }
  p->nextfamily[f]=up(std::min(ub,newupper));
 }
 if(mode>=5&&h!=0){
  int k=p->cur;std::copy_n(x,D,p->previous[k]);for(int j=0;j<D;j++)p->normalized[k][j]=float(double(x[j])/h);p->prevh[k]=h;
  for(int j=0;j<3;j++)p->prevtop[k][j]=top.id(j);
  std::copy(p->nextfamily.begin(),p->nextfamily.end(),p->history.begin()+k*p->fam.size());
  std::copy(p->nextleaf.begin(),p->nextleaf.end(),p->leafhistory.begin()+k*p->leaf.size());
  p->cur=(k+1)%K;p->used=std::min(K,p->used+1);
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();out[4]=first;out[5]=second;out[6]=full;out[7]=families;out[8]=metas;out[9]=opened;out[10]=early;out[11]=saved;out[12]=leafsaved;out[13]=initial.size();return 0;
}

// Exact fallback without an expanded weight matrix. Four reconstructed rows
// suffice; xi::Top retains at most three row pointers between insertions.
extern "C" int ask_exact(const Index*p,const float*x,int*out){
 if(!environment())return -1;for(int j=0;j<D;j++)if(!std::isfinite(x[j]))return -2;
 xi::Top top;std::array<std::array<float,D>,4> buf;int ids[4]={-2,-2,-2,-2};
 for(int i=0;i<p->n;i++){
  int slot=0;while(slot<4&&(ids[slot]==top.id(0)||ids[slot]==top.id(1)||ids[slot]==top.id(2)))slot++;
  if(slot==4)return -3;
  p->reconstruct(i,buf[slot].data());ids[slot]=i;top.add(i,buf[slot].data(),x);
 }
 for(int j=0;j<3;j++)out[j]=top.id(j);out[3]=top.fallbacks();out[6]=p->n;return 0;
}
