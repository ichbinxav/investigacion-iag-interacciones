// Exact nonnegative integer masses. Only Oracle::get exposes a scalar to the learner.
#include <cstdint>
#include <vector>
#include <fstream>
#include <iostream>
#include <string>
#include <cassert>
#include <algorithm>
#include <unordered_map>
#include <numeric>
using namespace std;
using U=uint64_t;
using Map=unordered_map<U,int>;
int bits(U a){return __builtin_popcountll(a);}
struct Oracle {
 private:
 vector<U> paths;
 Map cache;
 public:
 Oracle(const vector<U>&hidden):paths(hidden){cache.reserve(300000);}
 int queries() const {return int(cache.size());}
 int get(U A){
    auto it=cache.find(A); if(it!=cache.end())return it->second;
    int out=0;U notA=~A;
    for(U t:paths)out+=(t&notA)==0;
    cache[A]=out; return out;
 }
 void dump(string name) const {
    vector<pair<U,int>> v(cache.begin(),cache.end());sort(v.begin(),v.end());
    ofstream f(name);f<<"mask,numerator\n";for(auto a:v)f<<a.first<<","<<a.second<<"\n";
 }
};
int subsum(const Map&m,U a){
    int out=0;
    for(U b=a;b;b=(b-1)&a){ auto it=m.find(b); if(it!=m.end())out+=it->second;}
    auto it=m.find(0);if(it!=m.end())out+=it->second;return out;
}
vector<pair<U,int>> sortedmap(const Map&m){
    vector<pair<U,int>> v(m.begin(),m.end());
    sort(v.begin(),v.end(),[](auto a,auto b){
        return bits(a.first)!=bits(b.first)?bits(a.first)<bits(b.first):a.first<b.first;});
    return v;
}
void learn(Oracle&oracle,int n,string prefix){
    const U N=n==64?~U(0):((U(1)<<n)-1);int total=oracle.get(N);assert(total>0);
    vector<int> order(n),incident(n);
    for(int i=0;i<n;++i){order[i]=i; incident[i]=total-oracle.get(N^(U(1)<<i));}
    stable_sort(order.begin(),order.end(),[&](int a,int b){return incident[a]>incident[b];});
    ofstream data(prefix+"steps.csv");
    data<<"j,last_pixel,queries,cells,resolved_mass,unknown_mass,min_d95,max_d95,min_d99,max_d99,upper10,lower10,upper11,lower11,best_d_95_ignore,best_d_99_ignore\n";
    ofstream trace(prefix+"profiles.csv");
    trace<<"j,order,own,unresolved,tail_min,tail_max,error_ignore\n";
    Map m,exact;m[0]=total;int zero=oracle.get(0);if(zero)exact[0]=zero;
    U P=0;
    int first95=-1;
    auto record=[&](int j){
        vector<int>a(n+1),h(n+1),lo(n+1),hi(n+1),err(n+1);
        for(auto kv:m){int x=exact.count(kv.first)?exact.at(kv.first):0;assert(kv.second>=x);
            a[bits(kv.first)]+=x;h[bits(kv.first)]+=kv.second-x;}
        int own=accumulate(a.begin(),a.end(),0),unknown=accumulate(h.begin(),h.end(),0);
        assert(own+unknown==total && (j<n||unknown==0));
        for(int d=0;d<=n;d++){
            err[d]=unknown;
            for(int r=0;r<=n;r++){
                if(r>d){lo[d]+=a[r];hi[d]+=a[r];err[d]+=a[r];}
                if(r+1>d)lo[d]+=h[r];
                if(r+n-j>d)hi[d]+=h[r];
            }
            assert(lo[d]<=hi[d] && hi[d]<=err[d]);
            trace<<j<<","<<d<<","<<a[d]<<","<<h[d]<<","<<lo[d]<<","<<hi[d]<<","<<err[d]<<"\n";
        }
        auto degree=[&](const vector<int>&v,int f){for(int d=0;d<=n;d++)if(f*v[d]<=total)return d;return -1;};
        if(n>=11)data<<j<<","<<(j?order[j-1]+1:0)<<","<<oracle.queries()<<","<<m.size()<<","<<own<<","<<unknown<<","<<degree(lo,20)<<","<<degree(hi,20)<<","<<degree(lo,100)<<","<<degree(hi,100)<<","<<hi[10]<<","<<lo[10]<<","<<hi[11]<<","<<lo[11]<<","<<degree(err,20)<<","<<degree(err,100)<<"\n";
        if(first95<0&&degree(lo,20)==degree(hi,20)){
            first95=j;
            cout<<prefix<<"identification95 j="<<j<<" queries="<<oracle.queries()<<" d="<<degree(lo,20)<<endl;
        }
    };
    record(0);
    for(int j=1;j<=n;j++){
        U z=U(1)<<order[j-1];P|=z;U unprocessed=N^P;
        Map next;next.reserve(m.size()*2+1);
        for(auto kv:sortedmap(m)){
            U A=kv.first;int mass=kv.second;
            int own=exact.count(A)?exact.at(A):0;
            int b=mass;
            if(mass>own)b=oracle.get(A|unprocessed)-subsum(next,A);
            assert(b>=own && b<=mass);
            if(b)next[A]=b;
            if(mass>b){
                U C=A|z;int v=oracle.get(C)-subsum(exact,C);
                assert(v>=0 && v<=mass-b);
                if(v)exact[C]=v;
                next[C]=mass-b;
            }
        }
        m.swap(next);record(j);
    }
    assert(m==exact);
    cout<<prefix<<"full "<<oracle.queries()<<" interactions "<<m.size()<<endl;
    ofstream f(prefix+"learned.csv");f<<"mask,count\n";for(auto a:sortedmap(m))f<<a.first<<","<<a.second<<"\n";
}
int main(int argc,char**argv){
    assert(argc==4);
    ifstream f(argv[1]);U a;vector<U> v;while(f>>a)v.push_back(a);assert(!v.empty());
    Oracle oracle(v);learn(oracle,stoi(argv[2]),argv[3]);oracle.dump(string(argv[3])+"queries.csv");
    Map actual;for(U A:v)actual[A]++;ifstream g(string(argv[3])+"learned.csv");string line;getline(g,line);Map inferred;
    while(getline(g,line)){auto z=line.find(',');inferred[stoull(line.substr(0,z))]=stoi(line.substr(z+1));}
    assert(actual==inferred);
}
