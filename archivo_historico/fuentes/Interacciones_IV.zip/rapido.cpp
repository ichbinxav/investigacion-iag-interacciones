// Compiled single-image inference benchmark. Each call resets the pixel cache.
// A bucket contains exactly the trees waiting for its feature, linked by tree index.
#include <cstdint>
#include <vector>
#include <cassert>
#include <array>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <time.h>
#include <numeric>
using namespace std;
using U=uint64_t;
struct Node {uint16_t l,r,labels;uint8_t f,t;};
struct Sample {int id,y;array<int,64> x;};
struct Cache {
 private:const Sample&in;
 public:U mask=0;uint8_t x[64]{};
 Cache(const Sample&s):in(s){}
 inline int read(int f){
   if(!(mask>>f&1)){x[f]=in.x[f];mask|=U(1)<<f;}
   return x[f];
 }
};
struct Feedback {int pred,steps,resolved; U mask;};
struct alignas(16) Count {int8_t a[16]{};};
struct Wait {
 int head[64],count[64]{},next[101],cur[101]{};
 Count upper,lower;
 int unresolved=101;
 Wait(){fill(head,head+64,-1);}
 void add(int i,int f){next[i]=head[f];head[f]=i;++count[f];}
};
long long now(){
    struct timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return 1000000000LL*t.tv_sec+t.tv_nsec;
}
struct Engine{
    vector<Node> forest[101];
    Count label[1024];
    Wait init;
    Engine(istream&f){
        int n;f>>n;assert(n==101);
        for(int i=0;i<1024;i++)for(int x=0;x<10;x++)label[i].a[x]=(i>>x)&1;
        for(int i=0;i<n;i++){
            int length;f>>length;assert(length>1&&length<65535);auto&t=forest[i];t.resize(length);
            for(auto&nd:t){
                int feature,b,l,r,cls;f>>feature>>b>>l>>r>>cls;
                assert(feature<64&&b<17);
                nd.f=(feature<0?255:feature);nd.t=(feature<0?cls:b);nd.l=l<0?0:l;nd.r=r<0?0:r;
            }
            for(int j=length-1;j>=0;j--){Node&x=t[j];x.labels=x.f==255?(1<<x.t):(t[x.l].labels|t[x.r].labels);}
            init.add(i,t[0].f);
            for(int k=0;k<10;k++)init.upper.a[k]+=label[t[0].labels].a[k];
        }
        int v;for(int j=0;j<4*64;j++)f>>v;
    }
    template<bool stop> Feedback serial(Cache&panel)const{
        int votes[10]={},leader=0,steps=0;
        for(int i=0;i<101;i++){
            auto t=forest[i].data();int j=0;
            while(t[j].f!=255){
                const auto&a=t[j];steps++;j=panel.read(a.f)<=a.t?a.l:a.r;
            }
            int v=t[j].t;++votes[v];
            if(votes[v]>votes[leader]||(votes[v]==votes[leader]&&v<leader))leader=v;
            if(stop&&i>=50){
                int left=100-i;
                bool safe=true;
                for(int k=0;k<10;k++)if(k!=leader&&votes[k]+left+(k<leader)>votes[leader]){safe=false;break;}
                if(safe)return {leader,steps,i+1,panel.mask};
            }
        }
        return {leader,steps,101,panel.mask};
    }
    template<bool reachable> Feedback buckets(Cache&panel)const{
        Wait v=init;int steps=0;
        for(int step=0;step<64;step++){
            int f=0;for(int i=1;i<64;i++)if(v.count[i]>v.count[f])f=i;
            assert(v.count[f]>0 && !(panel.mask>>f&1));
            panel.read(f);v.count[f]=0;
            int j=v.head[f];v.head[f]=-1;
            while(j!=-1){
                int i=j;j=v.next[i];auto t=forest[i].data();
                int r=v.cur[i],pre=t[r].labels;
                do{
                    const Node&a=t[r];++steps;
                    r=panel.x[a.f]<=a.t?a.l:a.r;
                }while(t[r].f!=255 && (panel.mask>>t[r].f&1));
                auto&a=t[r];
                if(reachable){
                    int diff=pre^a.labels;
                    if(diff)for(int k=0;k<16;k++)v.upper.a[k]-=label[diff].a[k];
                }
                if(a.f==255 || (reachable&&!(a.labels&(a.labels-1)))){
                    v.lower.a[__builtin_ctz(a.labels)]++;--v.unresolved;
                }else{v.add(i,a.f);v.cur[i]=r;}
            }
            int w=0;
            for(int k=1;k<10;k++)if(v.lower.a[k]>v.lower.a[w])w=k;
            bool ok=true;
            for(int k=0;k<10;k++)if(k!=w){
                int u=reachable?v.upper.a[k]:v.lower.a[k]+v.unresolved;
                if(u+(k<w)>v.lower.a[w]){ok=false;break;}
            }
            if(ok)return {w,steps,101-v.unresolved,panel.mask};
        }
        assert(false);return {};
    }
    Feedback predict(const Sample&s,int a)const{
        Cache c(s);
        if(!a)return serial<false>(c);
        if(a==1)return serial<true>(c);
        if(a==2)return buckets<false>(c);
        return buckets<true>(c);
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    ifstream in(argv[1]);Engine engine(in);
    int nt;in>>nt;assert(nt==360);
    vector<Sample> samples(nt);
    for(auto&s:samples){in>>s.id>>s.y;for(auto&v:s.x)in>>v;}
    string tags[]={"full","serial","demand","reachable"};
    ofstream f(argv[2]);f<<"idx,method,prediction,reads,decisions,resolved,mask\n";
    for(auto&s:samples)for(int i=0;i<4;i++){
        auto v=engine.predict(s,i);
        f<<s.id<<","<<tags[i]<<","<<v.pred<<","<<__builtin_popcountll(v.mask)<<","<<v.steps<<","<<v.resolved<<","<<v.mask<<"\n";
    }
    ofstream g(argv[3]);g<<"run,method,ns_per_image,checksum\n";
    for(int r=-2;r<12;r++)for(int i=0;i<4;i++){
        int a=(i+r+4)%4,reps=8;
        long long start=now();U check=0;
        for(int j=0;j<reps;j++)for(auto&s:samples){
            auto v=engine.predict(s,a);check+=v.pred+v.mask+v.steps+v.resolved;
        }
        auto end=now();
        if(r>=0)g<<r<<","<<tags[a]<<","<<(end-start)/(nt*reps)<<","<<check<<"\n";
    }
}
