#include "kernel.hpp"
#include <iostream>
#include <fstream>
#include <iomanip>
#include <chrono>
#include <ctime>
#include <random>
#include <omp.h>
#include <sys/resource.h>
struct Block{double x[128];Bits y;int ref[6];};
using Dataset=vector<vector<Block>>;
Dataset load(){
 Dataset data(14);ifstream in("bank.bin",ios::binary);
 for(auto &series:data){
    int n=0;in.read((char*)&n,4);if(n<1||n>100000)throw runtime_error("invalid input");
    series.resize(n);
    for(auto &b:series){
      in.read((char*)b.x,sizeof b.x);in.read((char*)&b.y,16);in.read((char*)b.ref,24);
      if(!in)throw runtime_error("truncated");
    }
 }
 return data;
}
struct Oracle final:Instrument{
 private: Bits y;int a,b,mode;
 public: int calls=0;
 Oracle(Bits x,int f1=-1,int f2=-1,int k=0):y(x),a(f1),b(f2),mode(k){}
 int read(const int*idx,const int*w,int n)override{
    int sum=0;
    for(int i=0;i<n;++i)sum+=bit(y,idx[i])*w[i];
    int k=calls++;
    if(k==a||k==b){
      if(mode==0)return sum==0?1:0;
      if(mode==1)return sum+1;
      if(mode==2)return INT32_MAX;
      if(mode==3)return INT32_MIN;
      return sum-1;
    }
    return sum;
 }
};
struct Total{
 int q=0,bits=0,vol=0,sg=0,w=0,checks=0,restarts=0,err=0,n=0,diff=0;
 void add(const Answer&r,const Block&b){
   auto s=r.stats;q+=s.q;bits+=s.bits;vol+=s.vol;sg+=s.sign;w+=s.weighted;
   checks+=s.checks;restarts+=s.restarts;err+=pop(r.decoded^b.y);n++;
   diff+=int(s.q!=b.ref[1]||r.chosen!=b.ref[2]||s.bits!=b.ref[3]||s.vol!=b.ref[4]||s.sign!=b.ref[5]);
 }
};
const char*names[]={"count","moment6","balanced","reduced","deep","turbo"};
void run(const Dataset&data,int mode,int threads,int rep,int f=0,int fault=0,ofstream *detail=nullptr){
 using namespace chrono;
 vector<Total> totals(data.size());
 auto t=steady_clock::now();auto u=clock();
 #pragma omp parallel for schedule(dynamic,1) num_threads(threads) if(threads>1)
 for(int i=0;i<(int)data.size();i++){
    Controller c;
    int k=0;
    for(const Block &b:data[i]){
       Oracle dev(b.y,fault==1?0:fault==2?k%5:-1,fault==1?1:fault==2?5+k%13:-1,k%5);
       auto r=c.acquire(b.x,dev,(Mode)mode,f);
       assert(r.stats.q==dev.calls);
       totals[i].add(r,b);++k;
    }
 }
 double cpu=double(clock()-u)/CLOCKS_PER_SEC;
 double wall=duration<double>(steady_clock::now()-t).count();
 Total s;
 for(int i=0;i<(int)data.size();i++){
   auto&a=totals[i];s.n+=a.n;s.q+=a.q;s.bits+=a.bits;s.vol+=a.vol;s.sg+=a.sg;s.w+=a.w;s.checks+=a.checks;
   s.restarts+=a.restarts;s.err+=a.err;s.diff+=a.diff;
   if(detail)*detail<<names[mode]<<","<<i<<","<<a.n<<","<<a.q<<","<<a.bits<<","<<a.vol<<","<<a.sg<<","<<a.w<<","<<a.err<<"\n";
 }
 struct rusage ru;getrusage(RUSAGE_SELF,&ru);
 cout<<names[mode]<<","<<threads<<","<<rep<<","<<f<<","<<fault<<","<<s.n<<","<<s.q<<","<<s.bits<<","<<s.vol<<","<<s.sg<<","<<s.w<<","<<s.checks<<","<<s.restarts<<","<<s.err<<","<<s.diff<<","<<wall<<","<<cpu<<","<<ru.ru_maxrss<<endl;
 if(s.err)throw runtime_error("decode error");
}
int main(int argc,char**argv){
 auto data=load();int repeats=argc>1?atoi(argv[1]):1;
 cout<<setprecision(9)<<"mode,threads,rep,f,scenario,blocks,calls,bits,volume,signed,weighted,checks,restarts,errors,diff32,wall,cpu,peak_kib\n";
 if(argc>2){
  for(int m:{1,2,4,5})for(int z=0;z<3;z++)run(data,m,1,1,2,z);
  return 0;
 }
 ofstream detail("by_source.csv");detail<<"mode,source,blocks,calls,bits,volume,signed,weighted,errors\n";
 vector<int> modes={0,1,2,3,4,5};mt19937 rng(43);
 for(int r=0;r<=repeats;r++){
   shuffle(modes.begin(),modes.end(),rng);
   for(int m:modes)run(data,m,1,r,0,0,r==0?&detail:nullptr);
 }
 for(int r=0;r<=repeats;r++){
  shuffle(modes.begin(),modes.end(),rng);
  for(int m:modes)run(data,m,4,r);
 }
 return 0;
}
