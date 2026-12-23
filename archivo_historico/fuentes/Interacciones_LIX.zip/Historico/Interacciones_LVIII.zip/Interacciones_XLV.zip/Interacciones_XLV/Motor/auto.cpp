#define main benchmark_main
#include "bench.cpp"
#undef main
// Four distinct modes plus the two reference solvers. Historical profiling
// gives the CPU prior. No source-specific labels, counts or timings as inputs.
#include "advisor.hpp"
int main(int argc,char**argv){
 if(argc!=9){cerr<<"auto query weighted signed volume latency cpu verify f\n";return 1;}
 Tariff price{atof(argv[1]),atof(argv[2]),atof(argv[3]),atof(argv[4]),atof(argv[5]),atof(argv[6]),atof(argv[7])};
 int f=atoi(argv[8]);
 auto data=load();
 long long queries=0,errors=0,checked=0;double measured=0;
 int usage[6]={};
 auto start=chrono::steady_clock::now();auto t=clock();
 for(auto &series:data){
    Controller candidates[6];
    Advisor adviser(price,f);
    for(const Block &b:series){
        int choice=adviser.choice;
        Oracle sensor(b.y);
        auto r=candidates[choice].acquire(b.x,sensor,Mode(choice),f);
        queries+=r.stats.q;errors+=pop(r.decoded^b.y);checked+=r.stats.checks;
        usage[choice]++;measured+=price.eval(r.stats,0);
        array<Stats,6> logs{};
        if(adviser.audit()){
           for(int i=0;i<6;i++){
              Stats stats=r.stats;
              if(i!=choice){
                 Oracle replay(r.decoded);
                 auto alt=candidates[i].acquire(b.x,replay,Mode(i),f);
                 if(alt.decoded!=r.decoded)return 3;
                 stats=alt.stats;
              }
              logs[i]=stats;
           }

        }
        adviser.step(logs);
    }
 }
 double cpu=double(clock()-t)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<setprecision(10)<<price.query<<","<<price.weighted<<","<<price.sign<<","<<price.volume<<","<<price.latency<<","<<price.cpu<<","<<price.verify<<","<<f<<","<<queries<<","<<checked<<","<<errors<<","<<wall<<","<<cpu<<","<<measured+price.cpu*cpu*1e6;
 for(auto k:usage)cout<<","<<k;
 cout<<endl;
 if(errors)return 4;
}
