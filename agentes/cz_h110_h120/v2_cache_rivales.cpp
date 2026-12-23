#include <cstdint>
#include <cstddef>
using U=uint32_t;
// fórmula directa: techo(x p / q); división en coma flotante exacta para numeradores < 2^24
extern "C" void formula6(const U*__restrict X,U*__restrict Y,size_t N,const U*__restrict T){
 for(int h=0;h<6;h++){U p=T[34*h],q=T[34*h+1];U*__restrict y=Y+h*N;float f=q;
  if(q==1)for(size_t i=0;i<N;i++)y[i]=p*X[i];
  else for(size_t i=0;i<N;i++)y[i]=U(float(p*X[i]+q-1)/f);}}
// una sola división para las seis familias: periodo común L, salida por filas
extern "C" void comun6(const U*__restrict X,U*__restrict Y,size_t N,const U*__restrict T){
 U L=1;auto g=[](U a,U b){while(b){U c=a%b;a=b;b=c;}return a;};
 for(int h=0;h<6;h++){U q=T[34*h+1];L=L/g(L,q)*q;}
 U tab[60][6],P[6];for(int h=0;h<6;h++){U p=T[34*h],q=T[34*h+1];P[h]=L/q*p;for(U j=0;j<L;j++)tab[j][h]=(j*p+q-1)/q;}
 uint64_t f=((1ull<<32)+L-1)/L;
 for(size_t i=0;i<N;i++){U x=X[i],k=U((x*f)>>32);const U*t=tab[x-k*L];U*y=Y+6*i;for(int h=0;h<6;h++)y[h]=t[h]+k*P[h];}}
