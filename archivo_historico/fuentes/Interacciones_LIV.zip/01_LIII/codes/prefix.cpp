#include <bits/stdc++.h>
using namespace std;
int a[128],s,N[8][128],limit[128],bs[8][128];long long counts[8];
void go(int i){
 counts[i]++;
 if(i==5)return; if(i==7){
   cout<<"SOL "<<s<<endl;
   for(int j=0;j<128;j++)for(int k=0;k<N[i][j];k++)cout<<j<<" ";cout<<endl;
   for(int j=0;j<9;j++){int t=0;for(int z=0;z<7;z++)t|=((a[1<<z]>>j)&1)<<z;cout<<t+128<<" ";}cout<<endl;exit(0);
 }
 int n=1<<i, p[17],l=0;
 for(int j=0;j<n;j++)if(N[i][j])p[l++]=j;
 int q[17]={};int w=0;
 for(;;){
   if(!(w&1) && abs(17-2*w)<=limit[n]){
     int vals[64];
     for(int j=1;j<n;j++){int z=bs[i][j];
       for(int r=0;r<l;r++)z-=2*q[r]*(1-2*__builtin_parity(j&p[r]));
       if(abs(z)>limit[n+j])goto next;
       vals[j]=z;
     }
     bs[i+1][n]=17-2*w;
     for(int j=1;j<n;j++){bs[i+1][j]=bs[i][j];bs[i+1][j+n]=vals[j];}
     for(int j=0;j<l;j++){N[i+1][p[j]]=N[i][p[j]]-q[j];N[i+1][p[j]+n]=q[j];}
     go(i+1);
     for(int j=0;j<l;j++)N[i+1][p[j]]=N[i+1][p[j]+n]=0;
   }
   next:
   int r=0;
   while(r<l && q[r]==N[i][p[r]]){w-=q[r];q[r++]=0;}
   if(r==l)return;
   w++;q[r]++;
 }
}
int main(int argc,char**argv){
 s=atoi(argv[1]);int h=0;
 for(int j=s;j<9;j++)a[1<<h++]=1<<j;
 for(int j=1;j<s-1;j++)a[1<<h++]=1|(1<<j);
 for(int j=1;j<128;j++){if(j&(j-1))a[j]=a[j&(j-1)]^a[j&-j];limit[j]=8-abs(9-2*__builtin_popcount(a[j]));}
 N[0][0]=17;go(0);
 cout<<"PREFIJO "<<s<<" ";for(auto x:counts)cout<<x<<" ";cout<<endl;
}
