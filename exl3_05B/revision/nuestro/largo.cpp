// Viterbi sin compensacion, secuencia de n pesos, estado inicial 0, escala fija. sh bits de estado por paso: 1 (nuestra rejilla, S=64) o K (ventana de 16 bits).
#include <vector>
#include <cmath>
#include <cstdint>
#include <algorithm>
extern "C" double largo(const float*x,long filas,int n,int K,int v,int sh,const float*T,float sc){
 const int S=1<<v,Q=1<<K,mk=S-1;double tot=0;std::vector<float>d(S),e(S);
 for(long g=0;g<filas;g++){std::fill(d.begin(),d.end(),INFINITY);d[0]=0;
  for(int i=0;i<n;i++){float a=x[g*n+i];std::fill(e.begin(),e.end(),INFINITY);
   for(int s=0;s<S;s++){if(d[s]==INFINITY)continue;const float*L=T+((long)s<<K);for(int c=0;c<Q;c++){float z=a-sc*L[c],q=d[s]+z*z;int o=sh==1?((s<<1)|(c&1))&mk:((s<<K)|c)&mk;if(q<e[o])e[o]=q;}}
   std::swap(d,e);}
  tot+=*std::min_element(d.begin(),d.end());}
 return tot/(filas*n);}
