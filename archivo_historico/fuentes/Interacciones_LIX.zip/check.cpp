// Independent exact oracle for a dual distribution, six positions.
// Recursion operates on positive-weight candidates only. No DAG quotient.
#include <cstdint>
#include <unordered_map>
#include <cassert>
#include <algorithm>
#include <climits>
using Mask=uint64_t;
using Cost=int64_t;
struct Checker{
 int d;Cost*w;Mask zeros[21]={};int interval[21],flip[64][6]={};
 std::unordered_map<Mask,std::unordered_map<unsigned,Cost>> cache;
 Cost terminal(int x,unsigned seen){
  int value=__builtin_popcount(seen),debt=0;
  for(int j=5;j>=0;--j){
   int r=std::max(0,d-__builtin_popcount(seen&flip[x][j]));
   if(x&(1<<j)){value+=r+debt;debt=0;}
   else debt=std::max(debt,r);
  }
  return (value+debt)*w[x];
 }
 Cost minimum(Mask support,unsigned seen){
  if(!(support&(support-1)))return terminal(__builtin_ctzll(support),seen);
  auto &M=cache[support]; auto it=M.find(seen);
  if(it!=M.end())return it->second;
  Cost answer=LLONG_MAX;
  for(int a=20;a>=0;a--){
   Mask A=support&zeros[a];if(!A||A==support)continue;
   unsigned more=seen|(1u<<a);
   Cost v=minimum(support^A,more);
   if(v<answer)answer=std::min(answer,v+minimum(A,more));
  }
  M.emplace(seen,answer);return answer;
 }
 Cost run(){
  int a=0;
  for(int l=0;l<6;l++)for(int r=l;r<6;r++)interval[a++]=((2<<r)-(1<<l));
  Mask support=0;
  for(int x=0;x<64;x++)if(w[x]){
   support|=1ULL<<x;
   for(int q=0;q<21;q++){
    int m=interval[q];
    if(!(m&x))zeros[q]|=1ULL<<x;
    for(int j=0;j<6;j++)if(bool(x&m)!=bool((x^(1<<j))&m))flip[x][j]|=1u<<q;
   }
  }
  return minimum(support,0);
 }
};
extern "C" Cost check(int d,Cost*w){Checker c;c.d=d;c.w=w;return c.run();}
