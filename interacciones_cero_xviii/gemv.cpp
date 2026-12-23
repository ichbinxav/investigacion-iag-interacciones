#include "../interacciones_cero_xi/exacto/top.hpp"
extern "C" int rank_subset(const float*W,const float*x,const int*ids,int n,int*out){
 if(!xi::Top::environment_ok())return -1;xi::Top top;
 for(int j=0;j<n;j++){int i=ids[j];top.add(i,W+size_t(i)*512,x);}
 for(int j=0;j<3;j++)out[j]=top.id(j);return 0;
}
