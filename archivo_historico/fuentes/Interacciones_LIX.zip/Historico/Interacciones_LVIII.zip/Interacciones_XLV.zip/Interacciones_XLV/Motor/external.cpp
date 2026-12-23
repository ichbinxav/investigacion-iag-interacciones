#define main benchmark_main
#include "bench.cpp"
#undef main
#include "advisor.hpp"
int main(){
 cout<<"shuffle,id,count,moment6,balanced,turbo,deep,automatic,errors,positive\n";
 for(int u=0;u<2;++u){
  ifstream f(u?"shuffled.bin":"series.bin",ios::binary);
  Controller c[6],pool[6];Advisor adv({10,0,0,0,0,1,10},0);int b=0;
  double raw[256];
  while(f.read((char*)raw,sizeof raw)){
    double x[128];Bits y=0;
    for(int i=0;i<128;i++){x[i]=raw[i*2];if(raw[i*2+1])y|=one(i);}
    int err=0;cout<<u<<","<<b++;
    for(auto m:{COUNT,MOMENT,BALANCED,TURBO,DEEP}){
      Oracle dev(y);auto r=c[m].acquire(x,dev,m);
      err+=pop(r.decoded^y);cout<<","<<r.stats.q;
    }
    int j=adv.choice;
    Oracle dev(y);auto r=pool[j].acquire(x,dev,Mode(j));
    err+=pop(r.decoded^y);array<Stats,6> logs{};
    if(adv.audit())for(int m=0;m<6;m++){
        Oracle rep(r.decoded);logs[m]=m==j?r.stats:pool[m].acquire(x,rep,Mode(m)).stats;
    }
    adv.step(logs);
    cout<<","<<r.stats.q<<","<<err<<","<<pop(y)<<endl;
  }
  assert(b>0);
 }
}
