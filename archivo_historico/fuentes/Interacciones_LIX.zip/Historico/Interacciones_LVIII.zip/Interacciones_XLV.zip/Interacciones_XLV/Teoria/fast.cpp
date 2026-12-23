#include <algorithm>
#include <vector>
extern "C" double opt(int n,int m,const int *p,const int *children,double *values,int*policy){
 for(int i=0;i<n;++i){
  double best=1e100;int choice=-1;
  for(int j=p[i];j<p[i+1];j++){
    double v=values[children[2*j]]+values[children[2*j+1]];
    if(v<best){best=v;choice=j-p[i];}
  }
  policy[i]=choice;values[i]=best;
 }
 return values[n-1];
}
