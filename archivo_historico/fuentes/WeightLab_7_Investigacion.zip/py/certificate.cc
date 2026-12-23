#include <cfenv>
#include <cmath>
#include <algorithm>
#include <cassert>
#pragma STDC FENV_ACCESS ON
// Run with strict FP and directed rounding throughout the proof.
constexpr int G=50,K=8,T=1536,J=G*(K-1);
static inline double negsum(double a,double b){return (-a)-b;}
static inline double loglo(double x) {
 // 2 atanh((w-1)/(w+1)), w in [1,2). All positive terms rounded down.
 int e=0; double w=std::frexp(x,&e)*2; --e;
 double p=(w-1.)/(-negsum(w,1.)),s=p*p,r=0.;
 for(int i=39;i>=1;i-=2)r=1./i+s*r;
 // coarse outward constants around log(2), justified by the same series
 return e*(e>=0?0.693147180559944:0.693147180559947)+2*p*r;
}
extern "C" int check(const double *z,const double *h,const int *ref,const int *order,
                      const int *sequence,const double *mix,int cuts,const int *drop,double *out) {
 int prev=std::fegetround();
 if(std::fesetround(FE_DOWNWARD))return 1;
 int status=0;
 double sums[G*K]={},base=0;
 for(int u=0;u<cuts;u++){
    double weight=mix[u];if(!(weight>0&&std::isfinite(weight))){status=2;break;}
    double total[G*K]={},constant=0;
    for(int t=0;t<T;t++){
        const double* Z=z+t*G*K;const double* H=h+t*G*K;const int *ord=order+t*G*K;
        int pos[G]={};double val[G]={};double lower=0,negM=0,negQ=0;
        for(int j=0;j<G;j++){
            int b=j*K;
            bool seen[K]={};
            for(int i=0;i<K;i++){
                int v=ord[b+i];
                if(v<0||v>=K||seen[v]||!(Z[b+v]>0)||!std::isfinite(Z[b+v])||!std::isfinite(H[b+v])){status=3;goto finish;}
                seen[v]=true;
                if(i&&Z[b+v]<Z[b+ord[b+i-1]]){status=4;goto finish;}
            }
            double a=Z[b+ord[b]];lower+=a;negM-=a;negQ-=Z[b+ref[j]];
            total[b+ord[b]]+=H[b+ref[j]]-H[b+ord[b]];
        }
        constant+=loglo(lower/(-negQ));
        for(int l=0;l<J;l++){
            int id=sequence[(u*T+t)*J+l];
            if(id<0||id>=J){status=5;goto finish;}
            int j=id/(K-1),k=id%(K-1),b=j*K;
            if(pos[j]++!=k){status=6;goto finish;}
            int i0=b+ord[b+k],i1=b+ord[b+k+1];
            double d=Z[i1]-Z[i0]; // lower
            if(d>0)val[j]+=loglo(1.+d/(-negM));
            negM+=Z[i0]-Z[i1]; // updated lower bound on negative prefix
            total[i1]+=val[j]+(H[b+ref[j]]-H[i1]);
        }
    }
    for(int i=0;i<G*K;i++)sums[i]+=weight*total[i];
    base+=weight*constant;
 }
 for(int j=0;j<G*K;j++)if(drop[j]){
    double low=base;
    for(int i=0;i<G;i++)low+=(i==j/K?sums[j]:*std::min_element(sums+i*K,sums+(i+1)*K));
    out[j]=low;
    if(!(low>0&&std::isfinite(low)))status=7;
 }
finish:
 if(std::fesetround(prev))return 8;return status;
}
