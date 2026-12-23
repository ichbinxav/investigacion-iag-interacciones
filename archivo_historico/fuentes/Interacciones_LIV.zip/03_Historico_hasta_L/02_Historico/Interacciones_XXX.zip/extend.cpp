#include<vector>
#include<cstdio>
#include<cstdlib>
#include<algorithm>
using namespace std;
int p[20],n,w,k,mask;vector<signed char> opt,gre,cert;
int pc(int i){return __builtin_popcount(i);}
int terminal(int a,int f){
 int z=cert[a];for(int t=f;t;t=(t-1)&f)z=min(z,(int)cert[a|t]);return n-pc(f)-z;
}
int solve(int a,int b,int s){
 if(opt[s]!=-1)return opt[s];
 int f=mask^(a|b),t=0;
 for(int u=(1<<w)-1;u<=mask;u<<=1)if(pc(u&a)<k&&pc(u&b)<=w-k){t=u&f;break;}
 if(!t)return gre[s]=opt[s]=terminal(a,f);
 int best=n,j=31-__builtin_clz(t);
 for(int m=f;m;m&=m-1){
 int i=__builtin_ctz(m),bit=1<<i;
 int v=solve(a|bit,b,s+p[i]);
 if(v>=best&&i!=j)continue;
 v=max(v,solve(a,b|bit,s+2*p[i]));
 if(i==j)gre[s]=max(gre[s+p[i]],gre[s+2*p[i]]);
 best=min(best,v);
 }
 return opt[s]=best;
}
int main(int argc,char**argv){
 p[0]=1;for(int i=1;i<=16;i++)p[i]=3*p[i-1];
 for(n=15;n<=atoi(argv[1]);n++){
 mask=(1<<n)-1;
 for(w=2;w<=n;w++)for(k=1;k<=min((w+1)/2,atoi(argv[2]));k++){
 cert.resize(1<<n);
 for(int x=0;x<=mask;x++){
 int m=0;
 for(int u=(1<<w)-1;u<=mask;u<<=1){
 bool yes=pc(u&x)>=k;int d=yes?k:w-k+1,y=yes?u&x:u&~x;
 while(pc(y&m)<d)m|=1<<(31-__builtin_clz(y&~m));
 }
 cert[x]=pc(m);}
 opt.assign(p[n],-1);gre.assign(p[n],-1);
 int v=solve(0,0,0);
 printf("%d,%d,%d,%d,%d\n",n,w,k,v,int(gre[0]));fflush(stdout);
 }}}
