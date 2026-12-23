#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
struct Pair{int a,b;U diff;};
vector<Pair> pairs_;
long long nodes=0;
U solution;
bool dfs(const vector<int>& ids, U avail, int k, U chosen){
 ++nodes;
 if(ids.empty()){solution=chosen;return true;}
 if(!k || !avail)return false;
 U best=avail;
 int size=65;
 for(int id:ids){
  U diff=pairs_[id].diff&avail;
  int n=__builtin_popcountll(diff);
  if(!n)return false;
  if(n<size){best=diff;size=n;}
  if(size<=2)break;
 }
 // Each branch takes the first selected pixel in this difference.
 while(best){
  U bit=best&-best;best-=bit;avail^=bit;
  vector<int> left;
  for(int id:ids){
   U d=pairs_[id].diff;
   if(!(d&bit)){
    if(k==1||!(d&avail))goto reject;
    left.push_back(id);
   }
  }
  if(dfs(left,avail,k-1,chosen|bit))return true;
  reject:;
 }
 return false;
}
int main(){
 int n;if(scanf("%d",&n)!=1||n<1)return 1;
 vector<vector<int>> x(n,vector<int>(64));
 for(auto& row:x)for(auto& v:row)if(scanf("%d",&v)!=1)return 1;
 for(int i=0;i<n;i++)for(int j=0;j<i;j++){
  U d=0;for(int a=0;a<64;a++)if(x[i][a]!=x[j][a])d|=U(1)<<a;
  if(d)pairs_.push_back({i,j,d});
 }
 sort(pairs_.begin(),pairs_.end(),[](Pair a,Pair b){return __builtin_popcountll(a.diff)<__builtin_popcountll(b.diff);});
 vector<int> ids;for(int i=0;i<(int)pairs_.size();i++)ids.push_back(i);
 for(int k=0;k<=64;k++){nodes=0;bool ok=dfs(ids,~U(0),k,0);
 printf("%d %lld %d %llu\n",k,nodes,ok,(unsigned long long)solution);fflush(stdout);if(ok)return 0;}
}
