#pragma once
#include "kernel.hpp"
#include <fstream>
struct Tariff{
 double query,weighted,sign,volume,latency,cpu,verify;
 double eval(Stats s,double us)const{
   return (s.q-s.checks)*query+s.weighted*weighted+s.sign*sign+s.vol*volume
          +s.q*latency+us*cpu+s.checks*verify;
 }
};
struct Advisor{
 Tariff price;int f;
 array<double,6> us={},prior={},loss={};
 double replayCPU=0;
 int n=0,choice;
 Advisor(Tariff p,int faults):price(p),f(faults){
    ifstream in("prior.txt");int N;Stats stats;
    for(int i=0;i<6;i++){
      if(!(in>>N>>stats.q>>stats.weighted>>stats.sign>>stats.vol>>us[i]))
        throw runtime_error("invalid historical profile");
      stats.q+=f*N;stats.checks=f*N;stats.vol+=128*f*N;
      prior[i]=price.eval(stats,us[i]*N)/N;
      replayCPU+=us[i]*p.cpu;
    }
    choice=min_element(prior.begin(),prior.end())-prior.begin();
 }
 bool audit()const{
   // In the calibrated model even eliminating everything above the common
   // verification and one acquisition cannot cover this audit in the next 128 blocks.
   double floor=price.query+f*price.verify+(f+1)*price.latency;
   return (n%128)<4 && 128*(prior[choice]-floor)>4*(replayCPU-us[choice]*price.cpu);
 }
 void step(const array<Stats,6>&s){
   if(audit()){
     for(int i=0;i<6;i++)loss[i]=.97*loss[i]+(price.eval(s[i],us[i])-prior[i]);
     if(n%128==3){
        double best=1e300;
        for(int i=0;i<6;i++){
          double v=prior[i]+loss[i]/(32+(1-pow(.97,4*(1+n/128)))/.03);
          if(v<best){best=v;choice=i;}
        }
     }
   }
   ++n;
 }
};
