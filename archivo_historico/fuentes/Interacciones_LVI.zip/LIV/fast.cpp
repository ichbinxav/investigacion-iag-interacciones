#include<bits/stdc++.h>
using namespace std;
int a[128],s,N[8][128],limit[128],bs[8][128],x[128];long long counts[8];
vector<array<unsigned char,128>> maps[8];
void init(int i){
 int ext=min(i,9-s),u=i-ext;vector<int>e(ext),v(u+1);iota(e.begin(),e.end(),0);iota(v.begin(),v.end(),0);
 do{do{
 array<unsigned char,128>m{};for(int j=0;j<ext;j++)m[1<<j]=1<<e[j];
 for(int j=1;j<=u;j++)m[1<<(j+ext-1)]=(1<<ext)*(((1<<v[j])^(1<<v[0]))>>1);
 for(int j=1;j<(1<<i);j++)if(j&(j-1))m[j]=m[j&-j]^m[j&(j-1)];
 maps[i].push_back(m);
 }while(next_permutation(v.begin(),v.end()));}while(next_permutation(e.begin(),e.end()));
}
int C[128][128];
void go(int i){
 int n=1<<i;
 counts[i]++;
 if(i==7){
 cout<<"SOL "<<s<<endl;
 for(int j=0;j<17;j++){int t=0;for(int z=0;z<7;z++)t|=((x[1<<z]>>j)&1)<<z;cout<<t<<" ";}
 for(int j=0;j<9;j++){int t=0;for(int z=0;z<7;z++)t|=((a[1<<z]>>j)&1)<<z;cout<<t+128<<" ";}cout<<endl;exit(0);}
 for(auto &m:maps[i])for(int j=1;j<n;j++){int b=C[i][j]-C[i][m[j]];if(b<0)return;if(b>0)break;}
 int p[17]={};int l=0;
 for(int j=0;j<17;j++){int z=0; for(int k=0;k<i;k++)z|=((x[1<<k]>>j)&1)<<k;p[j]=z;}
 int pred[17]={};for(int j=0;j<17;j++)for(int k=16;k>j;k--)if(p[j]==p[k])pred[j]=1<<k;
 int q=0,r=0;
 while(true){
  if(!( __builtin_popcount(q)&1) && abs(17-2*__builtin_popcount(q))<=limit[n]){
    for(int j=0;j<n;j++){
      int w=__builtin_popcount(x[j]^q);
      if(abs(17-2*w)>limit[n+j])goto next;
      x[n+j]=x[j]^q;C[i+1][n+j]=w;C[i+1][j]=C[i][j];
    }
    go(i+1);
  }
  next:
  int j=0;
  while(j<17 && ((q>>j&1) || (pred[j] && !(q&pred[j]))))j++;
  if(j==17)return;
  q=(q>>j<<j)|(1<<j);
 }
}
int main(int argc,char**argv){
 s=atoi(argv[1]);int h=0;
 for(int j=s;j<9;j++)a[1<<h++]=1<<j;
 for(int j=1;j<s-1;j++)a[1<<h++]=1|(1<<j);
 for(int j=1;j<128;j++){if(j&(j-1))a[j]=a[j&(j-1)]^a[j&-j];limit[j]=8-abs(9-2*__builtin_popcount(a[j]));}
 for(int i=1;i<=6;i++)init(i);
 go(0);cout<<"NO "<<s<<" ";for(auto x:counts)cout<<x<<" ";cout<<endl;
}
