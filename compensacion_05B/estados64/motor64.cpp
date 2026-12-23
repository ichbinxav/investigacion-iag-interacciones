// Rejilla de 2^v estados (1 bit de estado por paso, estado inicial 0) con compensacion de error dentro del grupo, arrastrada por cada camino.
// Mismos bytes por grupo que encode22: FP16 + 128 codigos de b bits. valor(i) = escala * T[(estado<<b)|c]; estado = ((estado<<1)|(c&1)) & (2^v-1).
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
static void had(float*a){for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
static void pack(unsigned char*o,float s,const unsigned char*c,int b){int st=16*b+2;_Float16 h=(_Float16)s;std::memcpy(o,&h,2);std::memset(o+2,0,st-2);
 for(int i=0;i<128;i++){int f=i*b;unsigned w=(unsigned)c[i]<<(f%8);o[2+f/8]|=w&255;if(f%8+b>8)o[3+f/8]|=w>>8;}}
// t: objetivo (dominio had sin normalizar) m x 128; U: 128x128 triangular superior unidad; D: pivotes. Coste = sum_k D_k (e_k + sum_{j<k} e_j U_jk)^2
extern "C" void rejillaS(const float*t,float*rec,int m,int b,int v,const float*U,const float*D,const float*T,unsigned char*bytes,int refine){
 const int S=1<<v,mask=S-1,C=1<<b,stride=16*b+2;std::vector<float>F(2*S*128+16);float*F0=(float*)(((uintptr_t)F.data()+63)&~(uintptr_t)63);
 std::vector<unsigned char>pr(128*S),co(128*S);std::vector<float>d(S),nd(S),ne(S);
 for(int g=0;g<m;g++){const float*a=t+128*g;float ss=0;for(int i=0;i<128;i++)ss+=a[i]*a[i];
  float scale=(float)(_Float16)sqrtf(ss/128.f),bestscale=scale,besterr=INFINITY;unsigned char best[128],codes[128];float r[128];std::memset(best,0,128);
  for(int it=0;it<=refine;it++){if(!(scale>0))scale=0;
   std::fill(d.begin(),d.end(),INFINITY);d[0]=0;float*cur=F0,*nxt=F0+S*128;std::memset(cur,0,sizeof(float)*S*128);
   for(int i=0;i<128;i++){std::fill(nd.begin(),nd.end(),INFINITY);unsigned char*pi=&pr[i*S],*ci=&co[i*S];
    for(int p=0;p<S;p++){if(d[p]==INFINITY)continue;float z0=a[i]+cur[p*128+i];const float*L=T+((long)p<<b);
     for(int u=0;u<2;u++){float bq=INFINITY;int bc=u;for(int c=u;c<C;c+=2){float z=z0-scale*L[c],q=z*z;if(q<bq){bq=q;bc=c;}}
      int s=((p<<1)|u)&mask;float cost=d[p]+D[i]*bq;if(cost<nd[s]){nd[s]=cost;pi[s]=p;ci[s]=bc;ne[s]=a[i]-scale*L[bc];}}}
    const float*u=U+128*i;
    for(int s=0;s<S;s++){if(nd[s]==INFINITY)continue;const float*o=cur+128*pi[s];float*n=nxt+128*s;float e=ne[s];for(int k=i+1;k<128;k++)n[k]=o[k]+e*u[k];}
    std::swap(cur,nxt);std::swap(d,nd);}
   int st=std::min_element(d.begin(),d.end())-d.begin();
   for(int i=127;i>=0;i--){codes[i]=co[i*S+st];st=pr[i*S+st];}
   st=0;for(int i=0;i<128;i++){r[i]=T[((long)st<<b)|codes[i]];st=((st<<1)|(codes[i]&1))&mask;}
   float ta[128]={0},ra[128]={0};for(int j=0;j<128;j++){const float*u=U+128*j;ta[j]+=a[j];ra[j]+=r[j];for(int k=j+1;k<128;k++){ta[k]+=a[j]*u[k];ra[k]+=r[j]*u[k];}}
   float dot=0,rr=0,err=0;for(int i=0;i<128;i++){dot+=D[i]*ta[i]*ra[i];rr+=D[i]*ra[i]*ra[i];float z=ta[i]-scale*ra[i];err+=D[i]*z*z;}
   if(err<besterr){besterr=err;bestscale=scale;std::memcpy(best,codes,128);}
   float next=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(next==scale)break;scale=next;}
  pack(bytes+(long)g*stride,bestscale,best,b);int st=0;for(int i=0;i<128;i++){rec[128L*g+i]=bestscale*T[((long)st<<b)|best[i]];st=((st<<1)|(best[i]&1))&mask;}}}
extern "C" void decodificaS(const unsigned char*o,float*y,long ng,int b,int v,const float*T,const float*sign){
 int stride=16*b+2,mk=(1<<b)-1,mask=(1<<v)-1;for(long g=0;g<ng;g++){const unsigned char*q=o+g*stride;_Float16 h;std::memcpy(&h,q,2);float s=h,r[128];int st=0;q+=2;
  for(int i=0;i<128;i++){int f=i*b;unsigned w=q[f/8];if(f%8+b>8)w|=(unsigned)q[f/8+1]<<8;int c=(w>>(f%8))&mk;r[i]=s*T[((long)st<<b)|c];st=((st<<1)|(c&1))&mask;}
  had(r);for(int i=0;i<128;i++)y[128*g+i]=r[i]*(sign[i]/128.f);}}
