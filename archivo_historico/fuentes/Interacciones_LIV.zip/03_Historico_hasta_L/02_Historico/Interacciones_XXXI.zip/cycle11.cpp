#include<cstdio>
#include<unordered_map>
#include<algorithm>
using namespace std;
int main(){
for(int w=11;w<=11;w++)for(int k=2;k<=(w+1)/2;k++){
 using L=long long;unordered_map<L,int>A,B;int M=(1<<w)-1;for(int x=0;x<=M;x++)A[x]=0;
 unordered_map<L,int> snap;for(int n=w;n<=120;n++){
 if(n==3*w || n==5*w+1 || n==7*w+2)snap=A;
 if(n==4*w+1 || n==6*w+2 || n==8*w+3){
 bool ok=A.size()==snap.size();for(auto [s,v]:A)if(!snap.count(s)||v!=snap[s]+w-k){ok=false;break;}
 if(ok){printf("cycle,%d,%d,%d,%d,%zu\n",n,w,k,w-k,A.size());break;}
 }
 B.clear();int mx=-1;for(auto [s,v]:A){
 int x=s&M,m=(s>>w)&M,c=(s>>(2*w))&M;
 bool yes=__builtin_popcount(x)>=k;int t=yes?k:w-k+1,y=yes?x:M^x;
 while(__builtin_popcount(c&y)<t){c|=1<<(31-__builtin_clz(y&~c));--v;}
 while(__builtin_popcount(m&y)<t){m|=1<<(31-__builtin_clz(M^m));++v;}
 mx=max(mx,v);
 L b=(x>>1)|((m>>1)<<w)|(L(c>>1)<<(2*w));
 for(L z:{b,b+(1<<(w-1))}){auto it=B.find(z);if(it==B.end()||it->second<v)B[z]=v;}
 }
 int pred=(w-k)*((n+1)/(w+1))+min(w-k,max(0,(n-w)%(w+1)-2));
 printf("%d,%d,%d,%d,%d,%zu\n",n,w,k,mx,pred,A.size());if(pred!=mx)return 1;
 A.swap(B);
 }fflush(stdout);
}}
