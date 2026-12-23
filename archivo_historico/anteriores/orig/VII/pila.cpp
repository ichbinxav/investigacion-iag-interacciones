#include<bits/stdc++.h>
using namespace std;
using I=long long;
constexpr I neg=-1000000000000000LL;
struct Node {I w,v,top;};
vector<I> solve(vector<I> a,int K){
 int n=a.size(); I total=accumulate(a.begin(),a.end(),0LL);
 vector<I> p(n+1,neg),u(n+1),ans{total};p[0]=0;
 for(int k=1;k<=K;k++){
  vector<Node> s[2];I m[2]={neg,neg};u[0]=neg;
  for(int j=1;j<=n;j++){
   int c=(j-1)&1;m[c]=max(m[c],p[j-1]);
   for(int r=0;r<2;r++){
    I v=c==r?p[j-1]:neg;
    while(!s[r].empty()&&s[r].back().w>=a[j-1]){
     v=max(v,s[r].back().v);s[r].pop_back();
    }
    if(v>neg)s[r].push_back({a[j-1],v,max(a[j-1]+v,s[r].empty()?neg:s[r].back().top)});
   }
   u[j]=max(m[j&1],s[c].empty()?neg:s[c].back().top);
  }
  p.swap(u);ans.push_back(total-*max_element(p.begin(),p.end()));
 }
 return ans;
}
int main(){
 int n;while(cin>>n){vector<I>a(n);for(auto &x:a){cin>>x;x=abs(x);}for(auto x:solve(a,n))cout<<x<<" ";cout<<endl;}
 mt19937 gen(731);for(int N:{1000,10000,30000}){
 vector<I>a(N);for(auto &v:a)v=gen()%1000+1;
 auto t=chrono::steady_clock::now();auto v=solve(a,N);auto k=lower_bound(v.begin(),v.end(),v[0]/5,greater<I>())-v.begin();
 cerr<<N<<" "<<k<<" "<<v[k]<<" "<<v[0]/5<<" "<<v[k-1]<<" "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
 }
}
