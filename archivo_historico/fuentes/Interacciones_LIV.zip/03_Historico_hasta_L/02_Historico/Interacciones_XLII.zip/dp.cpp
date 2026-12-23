#include <algorithm>
using namespace std;
// add[i][d] = contradictions at i if capped age since last one is d
extern "C" int solve(int n,int m,const unsigned char* log,int* out){
 if(n<1||n>128||m<0||m>100000)return -1;
 int add[128][17]={},F[129][17],G[129][17]={};
 for(int t=0;t<m;t++){
  int i=log[3*t],j=log[3*t+1],z=log[3*t+2];
  if(i>=j||j>n||j-i>16||z>1)return -1;
  add[j-1][0]+=1-z; add[j-1][j-i]+=2*z-1;
 }
 for(int d=0;d<=16;d++) F[0][d]=d==16?0:1000000;
 for(int i=0;i<n;i++){
  for(int d=1;d<=16;d++)add[i][d]+=add[i][d-1];
  fill(F[i+1],F[i+1]+17,1000000);
  for(int d=0;d<=16;d++){
   int a=min(16,d+1);
   F[i+1][a]=min(F[i+1][a],F[i][d]+add[i][a]);
   F[i+1][0]=min(F[i+1][0],F[i][d]+add[i][0]);
  }
 }
 for(int i=n-1;i>=0;i--){
  out[2*i]=out[2*i+1]=1000000;
  for(int d=0;d<=16;d++){
   int a=min(16,d+1);
   int u=G[i+1][a]+add[i][a],v=G[i+1][0]+add[i][0];
   G[i][d]=min(u,v);
   out[2*i]=min(out[2*i],F[i][d]+u);
   out[2*i+1]=min(out[2*i+1],F[i][d]+v);
  }
 }
 return G[0][16];
}
