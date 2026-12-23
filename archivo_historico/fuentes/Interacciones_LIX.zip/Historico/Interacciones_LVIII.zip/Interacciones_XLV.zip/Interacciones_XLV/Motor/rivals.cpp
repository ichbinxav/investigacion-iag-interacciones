#define main benchmark_main
#include "bench.cpp"
#undef main
int main(){
auto data=load(); cout<<"source,block,Turbo,Deep";
for(int j=0;j<2*K;j++) cout<<",fixed"<<j;
cout<<"\n";
int s=0;for(auto& series:data){
Controller t,d;int i=0;
for(auto& b:series){
 Oracle o(b.y);
 auto a=t.acquire(b.x,o,TURBO),z=d.acquire(b.x,o,DEEP);
 assert(a.decoded==b.y&&z.decoded==b.y);
 cout<<s<<","<<i++<<","<<a.stats.q<<","<<z.stats.q;
 auto order=sortOrder(b.x);
 for(int j=0;j<2*K;j++){
 Oracle dev(b.y);Protocol io{dev,{}};
 int c=io.ask(tab.orig.data(),128,0);
 auto y=io.run(0,j<K?order:tab.orig,c,caps[j%K],0);
 assert(y==b.y);cout<<","<<dev.calls;
 }cout<<"\n";
}s++;
}}
