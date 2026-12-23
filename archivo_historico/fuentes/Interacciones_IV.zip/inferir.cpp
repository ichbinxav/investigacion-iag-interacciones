// Classification illustrates a sensor that reveals one input coordinate per read.
// Every access to the current example is mediated by Panel::reveal().
#include <array>
#include <vector>
#include <algorithm>
#include <numeric>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <cassert>
#include <chrono>
#include <cstdint>
using namespace std;
using U=uint64_t;
struct Node {int f,t,left,right,cls,down=0;};
using Tree=vector<Node>;
struct Sample{int id,y;array<int,64> x;};
struct Panel{
 private: const Sample &sample;
 public: int seen[64]{};U mask=0;int reads=0,nodes=0;
 Panel(const Sample &x):sample(x){}
 bool known(int b)const{return (mask>>b)&1;}
 int reveal(int b){
  if(!known(b)){mask|=U(1)<<b;seen[b]=sample.x[b];reads++;}
  return seen[b];
 }
};
struct Answer{int vote,reads,nodes,forced,lower,upper;U mask;};
struct Engine{
 vector<Tree> forest;
 int n;
 array<array<int,64>,4> ranks;
 Engine(istream&in){
    in>>n;assert(n>0&&n<=512);forest.resize(n);
    for(auto& tree:forest){
        int size;in>>size;tree.resize(size);
        for(auto& a:tree)in>>a.f>>a.t>>a.left>>a.right>>a.cls;
        for(int i=size-1;i>=0;i--){
          Node &a=tree[i];a.down=a.f<0?(1<<a.cls):tree[a.left].down|tree[a.right].down;
        }
    }
    for(auto& rank:ranks) for(int i=0;i<64;i++){int j;in>>j;rank[j]=i;}
 }
 int winner(int *score)const{return int(max_element(score,score+10)-score);}
 bool certified(int *lo,int *up,int c,int &u)const{
    u=0;
    for(int q=0;q<10;q++)if(q!=c){
      u=max(u,up[q]);
      if(lo[c]<up[q] || (lo[c]==up[q]&&q<c))return false;
    }
    return true;
 }
 // 0 all trees. 1 same order with an exact remaining-vote bound.
 Answer basic(Panel&panel,int mode)const{
    int votes[10]={};
    for(int j=0;j<n;j++){
      int cur=0;auto &tree=forest[j];
      while(tree[cur].f>=0){
        auto &a=tree[cur];panel.nodes++;
        cur=panel.reveal(a.f)<=a.t?a.left:a.right;
      }
      votes[tree[cur].cls]++;
      if((mode==1&&j+1>0)||j+1==n){
        int c=winner(votes);int up[10],mx;
        for(int q=0;q<10;q++)up[q]=votes[q]+n-1-j;
        if(certified(votes,up,c,mx))return {c,panel.reads,panel.nodes,j+1,votes[c],mx,panel.mask};
      }
    }
    assert(false);return {};
 }
 // Prefer features demanded by a large number of currently blocked trees.
 // Last variant also restricts potential votes to classes in the reachable subtree.
 Answer adaptive(Panel&panel,int mode)const{
    int cur[512]={},ids[512];iota(ids,ids+n,0);
    int left=n;int votes[10]={};
    for(int step=0;step<=64;step++){
        int wait[64]={},up[10]={},sz=0;
        for(int k=0;k<left;k++){
            int t=ids[k];const Tree&tree=forest[t];int &r=cur[t];
            while(tree[r].f>=0&&panel.known(tree[r].f)){
                const auto &a=tree[r];panel.nodes++;
                r=panel.seen[a.f]<=a.t?a.left:a.right;
            }
            const auto &a=tree[r];
            if(a.f<0){votes[a.cls]++;continue;}
            if(mode==7 && !(a.down&(a.down-1))){votes[__builtin_ctz(a.down)]++;continue;}
            ++wait[a.f];ids[sz++]=t;
            if(mode==7){int b=a.down;while(b){++up[__builtin_ctz(b)];b&=b-1;}}
        }
        left=sz;int c=winner(votes);int mx;
        for(int q=0;q<10;q++)up[q]=votes[q]+(mode==7?up[q]:left);
        if(certified(votes,up,c,mx))return {c,panel.reads,panel.nodes,n-left,votes[c],mx,panel.mask};
        int next=-1;
        if(mode>=6)next=int(max_element(wait,wait+64)-wait);
        else for(int i=0;i<64;i++)if(wait[i]&&(next<0||ranks[mode-2][i]<ranks[mode-2][next]))next=i;
        assert(next>=0&&next<64&&!panel.known(next)&&wait[next]);
        panel.reveal(next);
    }
    assert(false);return {};
 }
 Answer eval(const Sample&s,int mode)const{
    Panel panel(s);
    return mode<2?basic(panel,mode):adaptive(panel,mode);
 }
};
int main(int argc,char**argv){
   assert(argc==4);
   ifstream f(argv[1]);Engine model(f);
   int nt;f>>nt;assert(nt==360);
   vector<Sample> samples(nt);for(auto&s:samples){f>>s.id>>s.y;for(int &v:s.x)f>>v;}
   assert(f.good());
   ofstream out(argv[2]);out<<"idx,method,y,prediction,reads,decisions,resolved,lower,largest_upper,mask\n";
   string name[]={"full","serial","random","variance","incidence","backward","demand","reachable"};
   for(auto&s:samples){
       int p=model.eval(s,0).vote;
       for(int a=0;a<8;a++){
           Answer res=model.eval(s,a);assert(res.vote==p);
           out<<s.id<<","<<name[a]<<","<<s.y<<","<<p<<","<<res.reads<<","<<res.nodes<<","<<res.forced<<","<<res.lower<<","<<res.upper<<","<<res.mask<<"\n";
       }
   }
   ofstream timing(argv[3]);timing<<"run,method,ns_per_image,checksum\n";
   // Only the inference loop is timed, all images in memory. Median taken later.
   for(int r=-1;r<9;r++)for(int j=0;j<8;j++){
       int a=(j+r+8)%8;long long checksum=0;int reps=4;
       auto start=chrono::steady_clock::now();
       for(int rep=0;rep<reps;rep++)for(auto&s:samples){
           auto val=model.eval(s,a);checksum+=val.vote+val.reads+val.nodes+val.forced+val.lower+val.upper;
       }
       auto end=chrono::steady_clock::now();
       if(r>=0)timing<<r<<","<<name[a]<<","<<chrono::duration_cast<chrono::nanoseconds>(end-start).count()/(nt*reps)<<","<<checksum<<"\n";
   }
}
