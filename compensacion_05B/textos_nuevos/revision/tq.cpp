// own implementation: generic trellis + error feedback, and scalar GPTQ
#include <vector>
#include <thread>
#include <cmath>
#include <cstring>
#include <limits>
typedef float f; const int N=128;
static f h16(double x){return (f)(_Float16)(f)x;}
// a: target per row (already with cross-group feedback folded in), U unit upper, D pivots, val[S*C], nxt[S*C]
static void one(const f*a,f*out,int S,int C,const f*val,const int*nxt,const f*U,const f*D,int iters){
  double e2=0;for(int i=0;i<N;i++)e2+=(double)a[i]*a[i];f s=h16(std::sqrt(e2/N));double bestE=1e300;
  const f INF=std::numeric_limits<f>::infinity();
  std::vector<f>A(S*N),B(S*N),c0(S),c1(S);std::vector<int>bp(N*S),bc(N*S);std::vector<f>err(S);
  for(int it=0;it<iters;it++){
    std::fill(c0.begin(),c0.end(),INF);c0[0]=0;std::fill(A.begin(),A.end(),0.f);
    for(int i=0;i<N;i++){std::fill(c1.begin(),c1.end(),INF);int*P=&bp[i*S],*Q=&bc[i*S];
      for(int p=0;p<S;p++)if(c0[p]<INF){f z=a[i]+A[p*N+i];
        for(int c=0;c<C;c++){f r=z-s*val[p*C+c],k=c0[p]+D[i]*r*r;int n=nxt[p*C+c];if(k<c1[n]){c1[n]=k;P[n]=p;Q[n]=c;}}}
      for(int n=0;n<S;n++)if(c1[n]<INF){f e=a[i]-s*val[P[n]*C+Q[n]];const f*o=&A[P[n]*N];f*w=&B[n*N];const f*u=U+i*N;for(int k=i+1;k<N;k++)w[k]=o[k]+e*u[k];}
      A.swap(B);c0.swap(c1);}
    int st=0;for(int p=1;p<S;p++)if(c0[p]<c0[st])st=p;
    f r[N];for(int i=N-1;i>=0;i--){int p=bp[i*S+st];r[i]=val[p*C+bc[i*S+st]];st=p;}
    // quadratic form in U,D
    double ar=0,rr=0,aa=0;for(int k=0;k<N;k++){double x=0,y=0;for(int j=0;j<=k;j++){f u=j==k?1.f:U[j*N+k];x+=(double)a[j]*u;y+=(double)r[j]*u;}ar+=D[k]*x*y;rr+=D[k]*y*y;aa+=D[k]*x*x;}
    double E=aa-2*s*ar+(double)s*s*rr;if(E<bestE){bestE=E;for(int i=0;i<N;i++)out[i]=s*r[i];}
    f ns=h16(std::max(0.,ar/std::max(rr,1e-20)));if(ns==s)break;s=ns;}
}
static void sca(const f*a,f*out,int C,const f*U,const f*D){
  f mx=0;for(int i=0;i<N;i++)mx=std::max(mx,std::fabs(a[i]));f s0=2*mx/(C-1),bs=h16(s0);double be=1e300;
  for(int t=0;t<=70;t++){f s=h16(s0*(1-.01f*t));if(!(s>0))break;double e=0;for(int i=0;i<N;i++){f q=std::nearbyint(a[i]/s);q=std::min<f>(std::max<f>(q,-C/2),C/2-1);double z=a[i]-s*q;e+=D[i]*z*z;}if(e<be){be=e;bs=s;}}
  f w[N];memcpy(w,a,sizeof w);for(int i=0;i<N;i++){f q=std::nearbyint(w[i]/bs);q=std::min<f>(std::max<f>(q,-C/2),C/2-1);out[i]=q*bs;f e=a[i]-out[i];for(int k=i+1;k<N;k++)w[k]+=e*U[i*N+k];}
}
extern "C" void go(const f*a,f*out,int m,int S,int C,const f*val,const int*nxt,const f*U,const f*D,int iters){
  std::vector<std::thread>T;for(int t=0;t<3;t++)T.emplace_back([=]{for(int g=t;g<m;g+=3)if(S)one(a+g*N,out+g*N,S,C,val,nxt,U,D,iters);else sca(a+g*N,out+g*N,C,U,D);});for(auto&t:T)t.join();}
