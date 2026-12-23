#define main benchmark_main
#include "bench.cpp"
#undef main
// TEST ONLY. Three probes on separate physical channels, fallback to five.
// Replacement of failed channels can change adversarially on each read.
class Panel final:public Instrument{
 public:
  array<Bits,5> channels;int lane=0,calls=0;
  int read(const int*a,const int*w,int n)override{
    ++calls;int t=0;
    for(int j=0;j<n;j++)t+=bit(channels[lane],a[j])*w[j];
    return t;
  }
};
int main(){
 auto data=load();
 int count=0,errors=0,calls=0,restarts=0;
 for(auto&series:data){
    Controller init;int b=0;
    for(const Block &r:series){
      if((b++%10)==0){
       for(int i=0;i<5;i++)for(int j=0;j<i;j++)for(int k=0;k<3;k++){
          Bits z=r.y,m=k==0?(z&(z-1)):k==1?0:~Bits(0);
          Panel p;p.channels.fill(z);p.channels[i]=p.channels[j]=m;
          Controller c=init;
          Instrument* lanes[5]={&p,&p,&p,&p,&p};
          struct View:Instrument{
           Panel* p;int id;
           int read(const int*a,const int*w,int n)override{p->lane=id;return p->read(a,w,n);}
          } names[5];
          for(int l=0;l<5;l++){names[l].p=&p;names[l].id=l;lanes[l]=&names[l];}
          auto a=c.acquire(r.x,*lanes[0],DEEP,2,lanes);
          errors+=pop(z^a.decoded);calls+=p.calls;restarts+=a.stats.restarts;count++;
       }
      }
      Oracle dev(r.y);auto a=init.acquire(r.x,dev,DEEP);assert(a.decoded==r.y);
    }
 }
 cout<<count<<" "<<calls<<" "<<restarts<<" "<<errors<<endl;
 return errors?1:0;
}
