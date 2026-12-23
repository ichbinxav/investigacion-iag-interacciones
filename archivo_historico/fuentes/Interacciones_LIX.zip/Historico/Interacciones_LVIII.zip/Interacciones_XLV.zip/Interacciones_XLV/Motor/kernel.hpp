#pragma once
#include <algorithm>
#include <array>
#include <numeric>
#include <map>
#include <vector>
#include <cstdint>
#include <cmath>
#include <cassert>
#include <limits>
#include <stdexcept>
using namespace std;
using Bits=__uint128_t;
using Order=array<int,128>;
constexpr Bits one(int i){return Bits(1)<<i;}
inline int bit(Bits m,int i){return (m>>i)&1;}
inline Bits low(int n){return n==128?~Bits(0):one(n)-1;}
inline int pop(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
inline int width(unsigned x){return x?32-__builtin_clz(x):0;}
struct Tables {
 int pow[17][128],inv[17],pack[8];
 Order orig;
 Tables(){
  iota(orig.begin(),orig.end(),0);
  for(int j=0;j<128;j++){pow[0][j]=1;for(int a=1;a<=16;a++)pow[a][j]=pow[a-1][j]*(j+1)%131;}
  for(int i=1;i<=16;i++){inv[i]=1;while(inv[i]*i%131!=1)++inv[i];}
  for(int j=0;j<8;j++)pack[j]=1<<j;
 }
};
inline const Tables tab;
struct Invalid{};
struct Stats{
 int q=0,bits=0,vol=0,sign=0,weighted=0,checks=0,restarts=0;
};
struct Instrument{
 // The controller only sees a weighted sum. Weights are bounded and nonzero.
 virtual int read(const int* idx,const int* coeff,int len)=0;
 virtual ~Instrument()=default;
};
struct Protocol{
 Instrument& dev;
 Stats s;
 Instrument **lanes=nullptr;
 int ask(const int* a,int n,Bits pred,const int*w=nullptr,bool check=false){
    int coeff[128],base=0,span=0;
    for(int j=0;j<n;j++){
      int v=w?w[j]:1;span+=v;
      int b=bit(pred,a[j]);base+=b*v;coeff[j]=b?-v:v;
    }
    ++s.q;s.vol+=n;s.sign+=base!=0;s.bits+=width(span);s.weighted+=w!=nullptr;s.checks+=check;
    Instrument &active=(check && lanes)?*lanes[s.checks]:dev;
    int64_t v=(int64_t)active.read(a,coeff,n)+base;
    if(v<0||v>span)throw Invalid{};
    return (int)v;
 }
 Bits moments(const int*a,int n,int c,Bits pred){
    int t=min(c,n-c),p[17],e[17]={1};
    for(int j=1;j<=t;j++){
      const int*w=tab.pow[j];int u=ask(a,n,pred,w);
      if(t!=c)u=accumulate(w,w+n,0)-u;
      p[j]=u%131;
      int v=0;
      for(int k=1;k<=j;k++)v+=((k&1)?1:-1)*e[j-k]*p[k];
      e[j]=(v*tab.inv[j]%131+131)%131;
    }
    int roots=0;Bits out=0;
    for(int i=0;i<n;++i){
      int v=1;
      for(int j=1;j<=t;j++)v=(v*(i+1)+((j&1)?-e[j]:e[j]))%131;
      roots+=!v;if((v==0)==(t==c))out|=one(a[i]);
    }
    if(roots!=t)throw Invalid{};
    return out;
 }
 // cap=-1 uses byte packing with the last position deduced from c.
 // cap=-2 uses a count on the c largest ranks, then moments or splitting.
 Bits solve(const int*a,int n,int c,Bits pred,int cap){
    if(c<0||c>n)throw Invalid{};
    if(c==0)return 0;
    if(c==n){Bits out=0;for(int i=0;i<n;i++)out|=one(a[i]);return out;}
    if(cap==-1){
      Bits z=0;
      for(int i=0;i<n-1;i+=8){
       int h=min(8,n-1-i),r=ask(a+i,h,pred,tab.pack);
       for(int j=0;j<h;j++)if(r>>j&1)z|=one(a[i+j]);
      }
      int u=c-pop(z);if(u<0||u>1)throw Invalid{};
      return u?z|one(a[n-1]):z;
    }
    if(min(c,n-c)<=cap)return moments(a,n,c,pred);
    int h=cap==-2?n-c:n/2;
    int a0=ask(a,h,pred);int next=cap==-2?6:cap;
    Bits l=solve(a,h,a0,pred,next);
    return l|solve(a+h,n-h,c-a0,pred,next);
 }
 Bits run(Bits pred,const Order&o,int c,int cap,int f){
    Bits answer=solve(o.data(),128,c,pred,cap)^pred;
    for(int j=0;j<f;j++)if(ask(tab.orig.data(),128,answer,nullptr,true)!=0)throw Invalid{};
    return answer;
 }
 // A disagreement certifies at least one spent error. With f-1 left, repeat
 // each logical read until f responses agree. Panel model needs three matching
 // channels out of five. Measurements, checks and input volume are all charged.
 Bits repair(int f,const Order&o,Bits pred){
    if(f<1)throw runtime_error("unprotected response invalid");
    ++s.restarts;
    struct Reliable:Instrument{
      Protocol &parent;int quorum;int repetitions=0;
      Reliable(Protocol&p,int q):parent(p),quorum(q){}
      int read(const int*a,const int*w,int n)override{
        int val[2000],count[2000];int k=0,span=0;bool neg=false,weighted=false;
        for(int i=0;i<n;i++){span+=abs(w[i]);neg|=w[i]<0;weighted|=abs(w[i])>1;}
        for(int j=0;j<2*quorum-1;++j){
          auto &s=parent.s;++s.q;s.bits+=width(span);s.vol+=n;s.sign+=neg;s.weighted+=weighted;
          auto &dev=parent.lanes?*parent.lanes[j]:parent.dev;
          int u=dev.read(a,w,n);
          int i=0;while(i<k&&val[i]!=u)i++;
          if(i==k){val[k]=u;count[k++]=0;}
          if(++count[i]==quorum)return u;
        }
        throw runtime_error("fault budget exceeded");
      }
    } safe(*this,lanes?3:f);
    Protocol again{safe,{}};
    int c=again.ask(tab.orig.data(),128,pred);
    return again.run(pred,o,c,6,0);
 }
};
// Exact number of additional reads for a known, already decoded residual.
// No inverse polynomial, synthetic reads or access to future truth needed.
inline int cost(Bits y,int n,int cap){
 int c=pop(y);if(c==0||c==n)return 0;
 if(cap==-1)return (n+6)/8;
 int t=min(c,n-c);if(t<=cap)return t;
 int h=cap==-2?n-c:n/2,next=cap==-2?6:cap;
 return 1+cost(y&low(h),h,next)+cost(y>>h,n-h,next);
}
inline Bits perm(Bits y,const Order&o){
 if(!y)return 0;
 Bits z=0;
 for(int i=0;i<128;i++)if(bit(y,o[i]))z|=one(i);
 return z;
}
inline Order sortOrder(const double*x){
 Order o=tab.orig;
 bool byte=true;int cnt[256]={};
 for(int i=0;i<128;i++){
  if(!(x[i]>=0&&x[i]<=255&&x[i]==int(x[i]))){byte=false;break;}
  cnt[int(x[i])]++;
 }
 if(byte){
  int start=0;for(int&v:cnt){int k=v;v=start;start+=k;}
  for(int i=0;i<128;i++)o[cnt[int(x[i])]++]=i;
 }else stable_sort(o.begin(),o.end(),[x](int a,int b){return x[a]<x[b];});
 return o;
}
struct Window{
 // 32-block sliding histogram. Maintain both sample count and signed label difference.
 struct Cell {int n=0,v=0;};
 Cell small[512]={};bool dense=true;
 map<double,Cell> other;
 double aux[32][128];Bits ys[32];int used=0,head=0;
 void add(const double*x,Bits y,int d){
   for(int i=0;i<128;i++){
     double z=x[i];int v=d*(1-2*bit(y,i));
     if(dense && !(z>=0&&z<512&&z==int(z))){
        for(int j=0;j<512;j++)if(small[j].n)other[j]=small[j];
        dense=false;
     }
     if(dense){auto &c=small[int(z)];c.n+=d;c.v+=v;}
     else{
        auto p=other.try_emplace(z).first;auto &c=p->second;
        c.n+=d;c.v+=v;if(!c.n)other.erase(p);
     }
   }
 }
 void learn(const double*x,Bits y){
   if(used==32)add(aux[head],ys[head],-1);else used++;
   add(x,y,1);copy(x,x+128,aux[head]);ys[head]=y;head=(head+1)%32;
 }
 Bits threshold(const double*x)const{
   if(!used)return 0;
   int cur=0,lo=0,hi=0;double lv=-INFINITY,hv=-INFINITY;
   double last=-INFINITY;
   auto scan=[&](double v,const Cell&z){
     if(!z.n)return;
     // Score the cut before the next distinct value, preserving first tied minimum.
     if(cur<lo){lo=cur;lv=v;}
     if(cur>hi){hi=cur;hv=v;}
     cur+=z.v;last=v;
   };
   if(dense){for(int i=0;i<512;i++)scan(i,small[i]);}
   else for(auto &p:other)scan(p.first,p.second);
   if(cur<lo){lo=cur;lv=INFINITY;}
   if(cur>hi){hi=cur;hv=INFINITY;}
   bool left=lo<=cur-hi;
   double thr=left?lv:hv;
   Bits z=0;
   for(int i=0;i<128;i++)if((x[i]<thr)==left)z|=one(i);
   return z;
 }
};
struct Forecast{
 Bits prev=0;double rank[8]={},freq[128]={},score[5]={};
 Window win;
 array<Bits,5> guesses(const double*x,const Order&o){
   Bits r=0,m=0;
   for(int j=0;j<128;j++){if(rank[j>>4]>0)r|=one(o[j]);if(freq[j]>0)m|=one(j);}
   return {0,prev,r,m,win.threshold(x)};
 }
 void update(const double*x,const Order&o,Bits y,const array<Bits,5>&g){
   int cache[5];
   for(int j=0;j<5;j++){
     int i=0;for(;i<j&&g[i]!=g[j];i++){}
     if(i<j)cache[j]=cache[i];
     else{
       Bits e=y^g[j];int t=min(pop(e),128-pop(e));
       cache[j]=1+(t<=6?t:cost(perm(e,o),128,6));
     }
     score[j]=.95*score[j]+cache[j];
   }
   for(double &r:rank)r*=.98;
   for(int j=0;j<128;j++){
     rank[j>>4]+=2*bit(y,o[j])-1;
     freq[j]=.98*freq[j]+(2*bit(y,j)-1);
   }
   prev=y;win.learn(x,y);
 }
};
enum Mode {COUNT,MOMENT,BALANCED,REDUCED,DEEP,TURBO};
constexpr int caps[]={6,0,1,2,3,4,8,12,16,-1,-2};
constexpr int K=sizeof(caps)/sizeof(caps[0]);
struct Gate{
 double global[2*K]={},local[13][2*K]={};
 static int context(int c){int t=min(c,128-c);return t<=8?t:9+(t-9)/16;}
 int choose(int c,int lim)const{
   double bv=INFINITY;int p=0;int k=context(c);
   for(int j=0;j<lim;j++){
      double v=local[k][j]+.5*global[j];
      if(v<bv){bv=v;p=j;}
   }
   return p;
 }
 void update(Bits y,const Order&o,int lim){
   int c=pop(y),k=context(c);Bits sorted=perm(y,o);
   for(auto&r:local)for(int j=0;j<lim;j++)r[j]*=.95;
   for(int j=0;j<lim;j++){
     int v=cost(j<K?sorted:y,128,caps[j%K]);
     local[k][j]+=v;global[j]=.95*global[j]+.05*v;
   }
 }
};
struct Answer{Bits decoded;Stats stats;int chosen,plan;};
struct Controller{
 Forecast past;Gate gate;
 Answer acquire(const double* x,Instrument& sensor,Mode mode,int f=0,Instrument**lanes=nullptr){
    if(f<0||f>1000||(lanes&&(f!=2||lanes[0]!=&sensor)))throw invalid_argument("invalid budget or panel");
    Protocol io{sensor,{},lanes};
    bool predict=mode==BALANCED||mode==DEEP;
    bool conditional=mode>=REDUCED;
    Order o=tab.orig;array<Bits,5> g={};
    int j=0,a=0,c=0;Bits out=0;
    int lim=mode==REDUCED?K:2*K;
    if(predict){
       o=sortOrder(x);g=past.guesses(x,o);
       j=min_element(past.score,past.score+5)-past.score;
    }
    try{
       c=io.ask(tab.orig.data(),128,g[j]);
       if(conditional)a=gate.choose(c,lim);
       if(!predict&&c>0&&c<128)o=sortOrder(x);
       int cap=conditional?caps[a%K]:(mode==COUNT?0:6);
       out=io.run(g[j],a<K?o:tab.orig,c,cap,f);
    }catch(Invalid&){
       if(!predict)o=sortOrder(x);
       out=io.repair(f,o,g[j]);
    }
    // Learning is delayed until after validation or recovery.
    if(predict)past.update(x,o,out,g);
    if(conditional)gate.update(out^g[j],o,lim);
    return {out,io.s,j,a};
 }
};
