#include<bits/stdc++.h>
using namespace std;
using U=uint64_t;
struct T{int a,l,r;};
struct State{
 U s;vector<T> kids;vector<U>b;vector<int> rank,ind;
 int leaf=-1;
 int get(int h){
  return ind[rank[h>>6]+__builtin_popcountll(b[h>>6]&((1ULL<<(h&63))-1))];
 }
};
vector<State> st;
map<U,int> ids;
U yes[21];int masks[21],credit[64][6],C[64];
int init(U s){
 if(ids.count(s))return ids[s];
 State z;z.s=s;
 if((s&(s-1))==0)z.leaf=__builtin_ctzll(s);
 else{
 z.b.resize(1<<15);
 for(int a=0;a<21;++a){
  U y=s&yes[a];if(y && y!=s)z.kids.push_back({a,init(s^y),init(y)});
 }}
 int id=st.size();ids[s]=id;st.push_back(move(z));return id;
}
void visit(int i,int h){
 auto &z=st[i];if(z.leaf>=0)return;
 U m=1ULL<<(h&63);U &v=z.b[h>>6];if(v&m)return;v|=m;
 for(auto t:z.kids){int g=h|(1<<t.a);visit(t.l,g);visit(t.r,g);}
}
int root;
extern "C" void setup(){
 int a=0;
 for(int i=0;i<6;i++)for(int j=i+1;j<=6;j++,a++){
  int m=masks[a]=(1<<j)-(1<<i);
  for(int x=0;x<64;x++){
   if(x&m)yes[a]|=1ULL<<x;
   for(int k=0;k<6;k++)if((m>>k&1)&&((x&m&~(1<<k))==0))credit[x][k]|=1<<a;
  }
 }
 for(int x=0;x<64;x++)C[x]=__builtin_popcount(x)+__builtin_popcount((~x)&((x<<1)|1)&63);
 root=init(~0ULL);cerr<<"subsets "<<st.size()<<endl;visit(root,0);
 long long total=0;
 for(auto &z:st)if(z.leaf<0){
  int cnt=0;for(U b:z.b){z.rank.push_back(cnt);cnt+=__builtin_popcountll(b);}
  z.ind.resize(cnt);total+=cnt;
 }
 cerr<<"nonterminal histories "<<total<<endl;
}
int d;
int key(int x,int h){
 int saved=0,r=0;
 for(int i=0;i<6;i++){
  int c=min(d,__builtin_popcount(h&credit[x][i]));
  if(x>>i&1){saved+=r+c;r=0;}
  else if(i==0 || (x>>(i-1)&1))r=c;
  else r=min(r,c);
 }
 int extra=__builtin_popcount(h)-saved-r;
 assert(extra>=0 && extra<=21);return (x<<5)+extra;
}
struct VecHash{size_t operator()(vector<int> const&v)const{size_t h=0;for(int x:v)h=h*1000003+x;return h;}};
struct Node{int start,len;};
vector<Node> nodes;
vector<T> edges;
extern "C" void build(int dd){
 d=dd;nodes.clear();nodes.resize(2048);edges.clear();
 for(auto &z:st)if(z.leaf<0){
  unordered_map<vector<int>,int,VecHash> cache;
  vector<int> v(2*z.kids.size());int t=0;
  for(int i=0;i<(int)z.b.size();++i)for(U bits=z.b[i];bits;bits&=bits-1){
   int h=i*64+__builtin_ctzll(bits),j=0;
   for(auto e:z.kids){
    int g=h|(1<<e.a);for(auto u:{e.l,e.r}){
     auto &c=st[u];v[j++]=(c.leaf>=0)?key(c.leaf,g):c.get(g);
    }
   }
   auto p=cache.emplace(v,nodes.size());z.ind[t++]=p.first->second;
   if(p.second){
    nodes.push_back({(int)edges.size(),(int)z.kids.size()});j=0;
    for(auto e:z.kids){edges.push_back({e.a,v[j],v[j+1]});j+=2;}
   }
  }
 }
 cerr<<"d "<<d<<" nodes "<<nodes.size()<<" edges "<<edges.size()<<endl;
}
vector<int>pol;
void writeTree(int u,int*&out){
 if(u<2048){*out++=-(u>>5)-1;return;}
 auto e=edges[pol[u]];*out++=e.a;writeTree(e.l,out);writeTree(e.r,out);
}
template<class T> T solve(T*w,int*out){
 vector<T> val(nodes.size());pol.resize(nodes.size());
 for(int i=0;i<2048;i++)val[i]=w[i>>5]*(d*C[i>>5]+(i&31));
 for(int i=2048;i<(int)nodes.size();++i){
  auto z=nodes[i];for(int j=z.start;j<z.start+z.len;j++){
   auto e=edges[j];T v=val[e.l]+val[e.r];if(j==z.start||v<val[i]){val[i]=v;pol[i]=j;}
  }
 }
 int top=st[root].ind[0];writeTree(top,out);return val[top];
}
extern "C" double price(double*w,int*out){return solve(w,out);}
extern "C" int64_t exact(int64_t*w,int*out){return solve(w,out);}
