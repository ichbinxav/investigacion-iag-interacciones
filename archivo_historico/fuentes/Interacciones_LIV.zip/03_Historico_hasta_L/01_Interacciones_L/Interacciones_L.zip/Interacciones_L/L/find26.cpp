#include <bits/stdc++.h>
using namespace std;
int H[256][256],s[256],p[256];
int main(){
 mt19937 g(50);int best=100000;
 for(int i=0;i<256;i++)for(int j=0;j<256;j++)H[i][j]=1-2*__builtin_parity(i&j);
 for(int r=0;r<3000;r++){
  iota(p,p+256,0); shuffle(p,p+256,g);
  int score=0;
  auto pen=[](int x){int a=max(0,abs(x)-8);return a*a;};
  for(int j=1;j<256;j++){s[j]=0;for(int i=0;i<26;i++)s[j]+=H[p[i]][j];score+=pen(s[j]);}
  for(int t=0;t<60000;t++){
   int a=g()%26,b=26+g()%230;int next=0;
   for(int j=1;j<256;j++)next+=pen(s[j]+H[p[b]][j]-H[p[a]][j]);
   double temp=18.*exp(-3.3*t/60000.);
   if(next<=score||g()/(double)g.max()<exp((score-next)/temp)){
     for(int j=1;j<256;j++)s[j]+=H[p[b]][j]-H[p[a]][j];
     swap(p[a],p[b]);score=next;
     if(score<best){best=score;cerr<<r<<" "<<t<<" "<<best<<endl;}
     if(!score){for(int i=0;i<26;i++)cout<<p[i]<<endl;return 0;}
   }
  }
 }
}
