#define main benchmark44
#include "bench.cpp"
#undef main
#include "advisor45.hpp"
// All counterfactuals use the current answer AFTER verification. Histories
// of unselected arms update only at audits, exactly as they do at deployment.
int main(int argc,char**argv){
 if(argc!=9)return 1;
 Tariff fee{stod(argv[1]),stod(argv[2]),stod(argv[3]),stod(argv[4]),stod(argv[5]),stod(argv[6]),stod(argv[7])};
 int f=stoi(argv[8]);auto data=load();
 int q=0,errors=0,audits=0;double bill=0;int choices[6]={};
 auto st=clock();
 for(auto&series:data){
    Controller engine[6];Adaptive45 adv(fee,f);
    for(auto& b:series){
        int j=adv.choice;
        Oracle sensor(b.y);auto r=engine[j].acquire(b.x,sensor,Mode(j),f);
        q+=r.stats.q;bill+=fee.eval(r.stats,0);choices[j]++;
        errors+=pop(b.y^r.decoded);
        array<Stats,6> log{};
        if(adv.audit()){
            audits++;
            for(int i=0;i<6;i++){
                if(i==j)log[i]=r.stats;
                else{
                    Oracle replay(r.decoded);
                    auto alt=engine[i].acquire(b.x,replay,Mode(i),f);
                    if(alt.decoded!=r.decoded)return 2;
                    log[i]=alt.stats;
                }
            }
        }
        adv.step(log);
    }
 }
 double us=1e6*double(clock()-st)/CLOCKS_PER_SEC;
 cout<<fee.query<<","<<f<<","<<q<<","<<errors<<","<<audits<<","<<us<<","<<setprecision(13)<<bill+us*fee.cpu;
 for(auto a:choices)cout<<","<<a;
 cout<<endl;return errors!=0;
}
