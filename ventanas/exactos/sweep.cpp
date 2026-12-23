// usage: sweep n budget_sec outfile slice nslices
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <set>
#include <tuple>
#include <algorithm>
#include <chrono>
using namespace std;
static int n,w,k,m;
static int Cfull(const int*x){ int sel[32]={0}; int c=0;
  for(int j=0;j+w<=n;j++){ int ones=0; for(int i=j;i<j+w;i++) ones+=x[i];
    int t=ones>=k?1:0, need=t?k:m, have=0;
    for(int i=j;i<j+w;i++) if(x[i]==t&&sel[i]) have++;
    for(int i=j+w-1;i>=j&&have<need;i--) if(x[i]==t&&!sel[i]){sel[i]=1;have++;c++;} }
  return c; }
static int8_t *V,*M;
int solve(){
  m=w-k+1; uint64_t N=1; uint64_t p3[33]; for(int i=0;i<=n;i++){p3[i]=N; if(i<n)N*=3;}
  int d[32]; for(int i=0;i<n;i++) d[i]=2;
  for(int64_t idx=N-1; idx>=0; idx--){
    int unk=-1; for(int i=0;i<n;i++) if(d[i]==0){unk=i;break;}
    bool term=true; { int o=0,z=0; for(int i=0;i<w;i++){o+=d[i]==2; z+=d[i]==1;}
      for(int j=0;;j++){ if(o<k&&z<m){term=false;break;} if(j+w>=n)break;
        o+=(d[j+w]==2)-(d[j]==2); z+=(d[j+w]==1)-(d[j]==1);} }
    int mc; if(unk<0){int x[32]; for(int i=0;i<n;i++)x[i]=d[i]-1; mc=Cfull(x);} 
    else {int a=M[idx+p3[unk]],b=M[idx+2*p3[unk]]; mc=a<b?a:b;}
    M[idx]=mc;
    if(term) V[idx]=-mc; else { int best=127; for(int i=0;i<n;i++) if(d[i]==0){int a=V[idx+p3[i]],b=V[idx+2*p3[i]]; int v=1+(a>b?a:b); if(v<best)best=v;} V[idx]=best; }
    for(int i=0;i<n;i++){ if(d[i]>0){d[i]--;break;} else d[i]=2; }
  }
  return V[0];
}
int f(int n,int w,int k){int m=w-k+1,d=max(k,m)-1,q=(n-w)/(w+1),r=(n-w)%(w+1); return d*(1+q)+min(d,max(0,r-2));}
int lb(int n,int w,int k){int m=w-k+1,a=min(k,m),d=max(k,m)-1; return d*((n+a)/(w+a));}
int main(int argc,char**argv){
  n=atoi(argv[1]); double budget=atof(argv[2]); const char*out=argv[3]; int sl=atoi(argv[4]), ns=atoi(argv[5]);
  set<pair<int,int>> done; { FILE*fi=fopen(out,"r"); if(fi){int a,b,c; char buf[256]; while(fgets(buf,256,fi)){ if(sscanf(buf,"%d %d %d",&a,&b,&c)==3 && a==n) done.insert({b,c}); } fclose(fi);} }
  vector<tuple<int,int,int>> L; for(int W=3;W<=n;W++) for(int K=2;K<W;K++) if(!(getenv("HALF") && K>W+1-K)) L.push_back({-(f(n,W,K)-lb(n,W,K)),W,K});
  sort(L.begin(),L.end());
  uint64_t N=1; for(int i=0;i<n;i++) N*=3; V=(int8_t*)malloc(N); M=(int8_t*)malloc(N);
  auto t0=chrono::steady_clock::now(); double last=0; int cnt=0;
  for(size_t i=0;i<L.size();i++){ if((int)(i%ns)!=sl) continue; auto [g,W,K]=L[i]; if(done.count({W,K})) continue;
    double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count(); if(el+last*1.3>budget) break;
    auto t1=chrono::steady_clock::now(); w=W;k=K; int R=solve(); last=chrono::duration<double>(chrono::steady_clock::now()-t1).count();
    FILE*fo=fopen(out,"a"); fprintf(fo,"%d %d %d R=%d f=%d lb=%d %s t=%.1f\n",n,W,K,R,f(n,W,K),lb(n,W,K),R<f(n,W,K)?"COUNTEREXAMPLE":(R==f(n,W,K)?"eq":"GT"),last); fclose(fo); cnt++; }
  printf("did %d\n",cnt);
}
