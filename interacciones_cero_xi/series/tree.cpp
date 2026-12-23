#include <immintrin.h>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cstdint>
#include <chrono>
#include <limits>
using namespace std;
namespace {
constexpr int d=16;
using T=int16_t;
using Key=pair<int,int>;
struct Best {
 Key a={INT32_MAX,0},b=a,c=a;
 void add(Key k){
  if(k<c){c=k;if(c<b)swap(b,c);if(b<a)swap(a,b);}
 }
};
static inline int norm(__m256i r){
 auto p=_mm256_madd_epi16(r,r);
 auto t=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
 t=_mm_add_epi32(t,_mm_srli_si128(t,8));
 return _mm_cvtsi128_si32(_mm_add_epi32(t,_mm_srli_si128(t,4)));
}
static inline __m256i load(const T* p){return _mm256_loadu_si256((const __m256i*)p);}
struct Node{
 T lo[d],hi[d];int start,end,prev=-1,a=-1,b=-1;
 Key bound(__m256i x)const{
   auto l=load(lo),h=load(hi);
   auto dist=_mm256_sub_epi16(x,_mm256_min_epi16(h,_mm256_max_epi16(l,x)));
   return {norm(dist),prev};
 }
};
struct Tree{
 vector<int> order;vector<Node> nodes;
 const T *v;
 Tree(int n,const T* data):order(n),v(data){
   iota(order.begin(),order.end(),0);
   build(0,n);
 }
 int build(int s,int e){
  int i=nodes.size();
  Node f;f.start=s;f.end=e;f.prev=order[s];
  auto l=load(v+order[s]),h=l;
  for(int j=s+1;j<e;j++){
    f.prev=min(f.prev,order[j]);auto x=load(v+order[j]);
    l=_mm256_min_epi16(l,x);h=_mm256_max_epi16(h,x);
  }
  _mm256_storeu_si256((__m256i*)f.lo,l);_mm256_storeu_si256((__m256i*)f.hi,h);
  nodes.push_back(f);
  if(e-s>32){
   int k=0;
   for(int j=1;j<d;j++)if(f.hi[j]-f.lo[j]>f.hi[k]-f.lo[k])k=j;
   int m=(s+e)/2;
   nth_element(order.begin()+s,order.begin()+m,order.begin()+e,[&](int a,int b){
     return make_pair(v[a+k],a)<make_pair(v[b+k],b);
   });
   int a=build(s,m),b=build(m,e);
   nodes[i].a=a;nodes[i].b=b;
  }
  return i;
 }
 void find(int i,__m256i x,Best& best,int& seen,int& tested) const{
  const auto &f=nodes[i];
  if(f.a<0){
   seen+=f.end-f.start;
   for(int j=f.start;j<f.end;j++){
    int k=order[j];best.add({norm(_mm256_sub_epi16(x,load(v+k))),k});
   }
   return;
  }
  int a=f.a,b=f.b;auto l=nodes[a].bound(x),r=nodes[b].bound(x);tested+=2;
  if(r<l){swap(r,l);swap(a,b);}
  if(l<best.c)find(a,x,best,seen,tested);
  if(r<best.c)find(b,x,best,seen,tested);
 }
};
}
extern "C" Tree* buildtree(int n,const T* data){return new Tree(n,data);}
extern "C" void freetree(Tree* t){delete t;}
extern "C" void get3(Tree* t,const T* query,int*out,int fast){
 Best best;auto x=load(query);int count=0,tested=0;
 if(fast)t->find(0,x,best,count,tested);
 else {
   count=t->order.size();
   for(int j=0;j<count;j++)best.add({norm(_mm256_sub_epi16(x,load(t->v+j))),j});
 }
 out[0]=best.a.second;out[1]=best.b.second;out[2]=best.c.second;
 out[3]=count;out[4]=tested;out[5]=t->nodes.size();
}
