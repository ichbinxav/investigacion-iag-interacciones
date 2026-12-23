#include <queue>
#include <vector>
#include <random>
#include <chrono>
#include <iostream>
#include <sys/resource.h>
using namespace std;
int main(){
cout<<"n,steps,ms,remaining,peak_kib\n";
for(int n:{1024,65536,1048576}){
mt19937 g(49);uniform_real_distribution<double> d(.01,5);
auto t=chrono::steady_clock::now();
vector<double> v(n);priority_queue<pair<double,int>> pq;
auto gain=[](double s){return s*s/(s+1);};double total=0;
for(int i=0;i<n;++i){v[i]=d(g);total+=v[i];pq.emplace(gain(v[i]),i);}
for(int j=0;j<n/2;++j){auto a=pq.top();pq.pop();v[a.second]-=a.first;total-=a.first;pq.emplace(gain(v[a.second]),a.second);}
rusage r;getrusage(RUSAGE_SELF,&r);
cout<<n<<","<<n/2<<","<<chrono::duration<double,milli>(chrono::steady_clock::now()-t).count()<<","<<total<<","<<r.ru_maxrss<<"\n";
}}
