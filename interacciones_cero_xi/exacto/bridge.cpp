#include "top.hpp"
extern "C" int rank512(int n,const float* w,const float* x,int* out,double* floor){
    if(!xi::Top::environment_ok())return -1;
    xi::Top top;
    for(int i=0;i<n;++i)top.add(i,w+512*i,x);
    for(int i=0;i<3;i++)out[i]=top.id(i);
    *floor=top.floor();
    return top.fallbacks();
}
