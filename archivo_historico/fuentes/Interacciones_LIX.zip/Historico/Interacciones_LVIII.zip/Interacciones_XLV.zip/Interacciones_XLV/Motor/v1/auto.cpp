#define main benchmark_main
#include "bench.cpp"
#undef main
// Four distinct modes plus the two reference solvers. Historical profiling
// gives the CPU prior. No source-specific labels, counts or timings as inputs.
struct Tariff{
 double query,weighted,sign,volume,latency,cpu,verify;
 double eval(Stats s,double us)const{
   return (s.q-s.checks)*query+s.weighted*weighted+s.sign*sign+s.vol*volume
          +s.q*latency+us*cpu+s.checks*verify;
 }
};
int main(int argc,char**argv){
 if(argc!=9){cerr<<"auto query weighted signed volume latency cpu verify f\n";return 1;}
 Tariff price{atof(argv[1]),atof(argv[2]),atof(argv[3]),atof(argv[4]),atof(argv[5]),atof(argv[6]),atof(argv[7])};
 int f=atoi(argv[8]);
 auto data=load();
 ifstream calibration("calibration.txt");double us[6];for(auto &u:us)if(!(calibration>>u))return 2;
 long long queries=0,errors=0,checked=0;double measured=0;
 int usage[6]={};
 auto start=chrono::steady_clock::now();auto t=clock();
 for(auto &series:data){
    Controller candidates[6];
    double loss[6]={};
    // First 16 blocks use the fast unsigned mode. Replay on the validated
    // reconstruction, never on a hidden block. Then freeze only the mode.
    int n=0,choice=TURBO;
    for(const Block &b:series){
        Oracle sensor(b.y);
        auto r=candidates[choice].acquire(b.x,sensor,Mode(choice),f);
        queries+=r.stats.q;errors+=pop(r.decoded^b.y);checked+=r.stats.checks;
        usage[choice]++;measured+=price.eval(r.stats,0);
        if(n<16){
           for(int i=0;i<6;i++){
              Stats stats=r.stats;
              if(i!=choice){
                 Oracle replay(r.decoded);
                 auto alt=candidates[i].acquire(b.x,replay,Mode(i),f);
                 if(alt.decoded!=r.decoded)return 3;
                 stats=alt.stats;
              }
              loss[i]+=price.eval(stats,us[i]);
           }
           if(n==15)choice=min_element(loss,loss+6)-loss;
        }
        n++;
    }
 }
 double cpu=double(clock()-t)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<setprecision(10)<<price.query<<","<<price.weighted<<","<<price.sign<<","<<price.volume<<","<<price.latency<<","<<price.cpu<<","<<price.verify<<","<<f<<","<<queries<<","<<checked<<","<<errors<<","<<wall<<","<<cpu<<","<<measured+price.cpu*cpu*1e6;
 for(auto k:usage)cout<<","<<k;
 cout<<endl;
 if(errors)return 4;
}
