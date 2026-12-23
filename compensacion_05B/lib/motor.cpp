// Codec de rejilla de 4 estados con compensacion de error dentro del grupo.
// Mismo formato de bytes que encode22 (FP16 + 128 codigos de b bits).
// Dominio "a": a = had(x*signo) (sin normalizar), igual que encode22.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
static void had(float *a){for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
static const int coset[4][2]={{0,2},{3,1},{2,0},{1,3}};
static void pack(unsigned char*o,float s,const unsigned char*c,int b){
 int stride=16*b+2;_Float16 sh=(_Float16)s;std::memcpy(o,&sh,2);std::memset(o+2,0,stride-2);
 for(int i=0;i<128;i++){int off=i*b;unsigned w=(unsigned)c[i]<<(off%8);o[2+off/8]|=w&255;if(off%8+b>8)o[3+off/8]|=w>>8;}}
extern "C" void rotar(const float*x,float*a,long ng,const float*sign){
 for(long g=0;g<ng;g++){float*q=a+128*g;for(int i=0;i<128;i++)q[i]=x[128*g+i]*sign[i];had(q);}}
extern "C" void desrotar(const float*a,float*x,long ng,const float*sign){
 for(long g=0;g<ng;g++){float r[128];std::memcpy(r,a+128*g,512);had(r);for(int i=0;i<128;i++)x[128*g+i]=r[i]*(sign[i]/128.f);}}
// t: objetivo (dominio a) de m filas x 128. U: 128x128 triangular superior unidad (fila j, col k>j). D: pivotes.
// Coste = sum_k D_k ( e_k + sum_{j<k} e_j U_jk )^2. Escribe reconstruccion r (dominio a) y bytes.
extern "C" void rejilla(const float*t,float*rec,int m,int b,const float*U,const float*D,const float*lut,unsigned char*bytes,int refine){
 int stride=16*b+2,levels=2<<b;
 for(int g=0;g<m;g++){
  const float*a=t+128*g;float ss=0;for(int i=0;i<128;i++)ss+=a[i]*a[i];
  ss/=128.f; // encode22: ss=sum x^2 = sum a^2/128 ; sqrt da la rms de a
  float scale=(float)(_Float16)sqrtf(ss),bestscale=scale,besterr=INFINITY;unsigned char best[128],codes[128];float r[128];
  for(int it=0;it<=refine;it++){
   if(!(scale>0))scale=0;
   float d[4]={0,INFINITY,INFINITY,INFINITY};unsigned char pred[128][4],code[128][4];
   alignas(64) float fb[2][4][128];std::memset(fb,0,sizeof fb);int cur=0;
   for(int i=0;i<128;i++){
    float nd[4]={INFINITY,INFINITY,INFINITY,INFINITY},ne[4]={0,0,0,0};
    for(int p=0;p<4;p++){ if(d[p]==INFINITY)continue; float z0=a[i]+fb[cur][p][i];
     for(int v=0;v<2;v++){int k=coset[p][v],s=(p&1)*2+v;float bq=INFINITY,be=0;int bj=k;
      for(int j=k;j<levels;j+=4){float z=z0-scale*lut[j],q=z*z;if(q<bq){bq=q;bj=j;}}
      float cost=d[p]+D[i]*bq;
      if(cost<nd[s]){nd[s]=cost;pred[i][s]=p;code[i][s]=bj;ne[s]=a[i]-scale*lut[bj];}}}
    const float*u=U+128*i;
    for(int s=0;s<4;s++){ if(nd[s]==INFINITY)continue;const float*o=fb[cur][pred[i][s]];float*n=fb[cur^1][s];float e=ne[s];
     for(int k=i+1;k<128;k++)n[k]=o[k]+e*u[k];}
    cur^=1;std::copy(nd,nd+4,d);
   }
   int st=std::min_element(d,d+4)-d;
   for(int i=127;i>=0;i--){int j=code[i][st];codes[i]=(j/4)*2+(st&1);r[i]=lut[j];st=pred[i][st];}
   // minimos cuadrados de la escala con la forma cuadratica completa del grupo
   float ta[128],ra[128];std::memset(ta,0,512);std::memset(ra,0,512);
   for(int j=0;j<128;j++){const float*u=U+128*j;ta[j]+=a[j];ra[j]+=r[j];for(int k=j+1;k<128;k++){ta[k]+=a[j]*u[k];ra[k]+=r[j]*u[k];}}
   float dot=0,rr=0,err=0;
   for(int i=127;i>=0;i--){dot+=D[i]*ta[i]*ra[i];rr+=D[i]*ra[i]*ra[i];float z=ta[i]-scale*ra[i];err+=D[i]*z*z;}
   if(err<besterr){besterr=err;bestscale=scale;std::memcpy(best,codes,128);}
   float next=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(next==scale)break;scale=next;
  }
  pack(bytes+g*stride,bestscale,best,b);int p=0;
  for(int i=0;i<128;i++){int c=best[i],v=c&1,j=(c/2)*4+coset[p][v];rec[128*g+i]=lut[j]*bestscale;p=(p&1)*2+v;}
 }
}
// Cuadricula escalar simetrica de GPTQ (niveles 0..L-1, cero L/2), con o sin busqueda de escala por MSE.
// Compensacion secuencial dentro del grupo con U; con U=I es el redondeo normal.
extern "C" void escalar(const float*t,float*rec,int m,int b,const float*U,const float*D,unsigned char*bytes,int mse){
 int L=1<<b,stride=16*b+2;
 for(int g=0;g<m;g++){
  const float*a=t+128*g;float mx=0;for(int i=0;i<128;i++)mx=std::max(mx,std::abs(a[i]));
  float s0=2*mx/(L-1),bs=(float)(_Float16)s0,be=INFINITY;
  if(mse)for(int f=0;f<=70;f++){float s=(float)(_Float16)(s0*(1.f-.01f*f));if(!(s>0))break;float e=0;
   for(int i=0;i<128;i++){float q=std::clamp(std::nearbyint(a[i]/s),-(float)(L/2),(float)(L/2-1)),z=a[i]-s*q;e+=D[i]*z*z;}
   if(e<be){be=e;bs=s;}}
  float w[128];std::memcpy(w,a,512);unsigned char c[128];
  for(int i=0;i<128;i++){float q=bs>0?std::clamp(std::nearbyint(w[i]/bs),-(float)(L/2),(float)(L/2-1)):0;c[i]=(int)q+L/2;
   rec[128*g+i]=q*bs;float e=a[i]-q*bs;const float*u=U+128*i;for(int k=i+1;k<128;k++)w[k]+=e*u[k];}
  pack(bytes+g*stride,bs,c,b);
 }
}
// Decodificador rapido desde bytes (mismo formato). modo 1 = rejilla+Hadamard, 0 = escalar simetrica.
extern "C" void decodifica(const unsigned char*o,float*y,long ng,int b,const float*lut,const float*sign,int modo){
 int stride=16*b+2,mask=(1<<b)-1;
 for(long g=0;g<ng;g++){const unsigned char*q=o+g*stride;_Float16 sh;std::memcpy(&sh,q,2);float s=sh,r[128];int p=0;q+=2;
  for(int i=0;i<128;i++){int off=i*b;unsigned w=q[off/8];if(off%8+b>8)w|=(unsigned)q[off/8+1]<<8;int c=(w>>(off%8))&mask;
   if(modo){int v=c&1,j=(c/2)*4+coset[p][v];r[i]=lut[j]*s;p=(p&1)*2+v;}else r[i]=(c-(1<<b)/2)*s;}
  if(modo){had(r);for(int i=0;i<128;i++)y[128*g+i]=r[i]*(sign[i]/128.f);}else std::memcpy(y+128*g,r,512);}}
