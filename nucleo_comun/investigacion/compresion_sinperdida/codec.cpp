// rANS estatico, 8 hilos entrelazados, bloques independientes de 128x128 pesos. Tablas de 12 bits.
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef uint64_t u64;
struct E{u16 f,b;u32 s;};
static void norma(const u64*c,int A,u16*f){u64 n=0;for(int i=0;i<A;i++)n+=c[i];if(!n){for(int i=0;i<A;i++)f[i]=0;f[0]=4096;return;}
 int t=0;for(int i=0;i<A;i++){f[i]=c[i]?std::max<int>(1,(int)std::floor(4096.0*c[i]/n)):0;t+=f[i];}
 while(t!=4096){int d=t<4096?1:-1,m=-1;double bg=-1e300;for(int i=0;i<A;i++)if(c[i]&&(d>0||f[i]>1)){double g=c[i]*std::log2((f[i]+d)/(double)f[i]);if(g>bg){bg=g;m=i;}}f[m]+=d;t+=d;}}
static void tabla(const u16*f,int A,E*t){int c=0;for(int i=0;i<A;i++)for(int j=0;j<f[i];j++,c++)t[c]={f[i],(u16)j,(u32)i};}
static inline int nib(const u32*w,int64_t O,int i,int64_t o){return w[(i>>3)*O+o]>>(4*(i&7))&15;}
extern "C"{
// w: qweight [I/8,O]; K tablas; cl: clase por grupo [I/128,O] (K=1: se ignora)
int64_t enc(const u32*w,int64_t I,int64_t O,int K,const u8*cl,u8*out){
 std::vector<u64> c(K*16);int64_t G=I/128;
 for(int64_t g=0;g<G;g++)for(int i=0;i<128;i++)for(int64_t o=0;o<O;o++)c[(K>1?cl[g*O+o]:0)*16+nib(w,O,g*128+i,o)]++;
 std::vector<u16> f(K*16),a(K*16);u8*p=out;
 for(int k=0;k<K;k++){norma(&c[k*16],16,&f[k*16]);int s=0;for(int i=0;i<16;i++){a[k*16+i]=s;s+=f[k*16+i];}}
 memcpy(p,f.data(),K*32);p+=K*32;
 if(K>1){for(int64_t j=0;j<G*O;j+=2)*p++=cl[j]|cl[j+1]<<4;}
 int64_t nb=G*(O/128);u8*of=p;p+=4*nb;u8*base=p;std::vector<u16> z;
 for(int64_t g=0,b=0;g<G;g++)for(int64_t B=0;B<O/128;B++,b++){
  u32 x[8];for(auto&y:x)y=1<<16;z.clear();
  for(int i=127;i>=0;i--)for(int j=127;j>=0;j--){int64_t o=B*128+j;int s=(K>1?cl[g*O+o]:0)*16+nib(w,O,g*128+i,o);u32&y=x[j&7];
   if((u64)y>=((u64)f[s]<<20)){z.push_back(y);y>>=16;}y=(y/f[s]<<12)+y%f[s]+a[s];}
  u32 off=p-base;memcpy(of+4*b,&off,4);memcpy(p,x,32);p+=32;std::reverse(z.begin(),z.end());memcpy(p,z.data(),2*z.size());p+=2*z.size();}
 return p-out;}
void dec(const u8*in,int64_t I,int64_t O,int K,u32*w){
 int64_t G=I/128;std::vector<u16> f(K*16);memcpy(f.data(),in,K*32);in+=K*32;std::vector<E> T(K*4096);for(int k=0;k<K;k++)tabla(&f[k*16],16,&T[k*4096]);
 const u8*cl=in;if(K>1)in+=G*O/2;const u8*of=in;in+=4*G*(O/128);memset(w,0,I/8*O*4);
 for(int64_t g=0,b=0;g<G;g++)for(int64_t B=0;B<O/128;B++,b++){u32 off;memcpy(&off,of+4*b,4);u32 x[8];memcpy(x,in+off,32);const u8*z=in+off+32;
  const E*t[128];for(int j=0;j<128;j++){int64_t q=g*O+B*128+j;t[j]=&T[K>1?(cl[q>>1]>>(4*(q&1))&15)*4096:0];}
  for(int i=0;i<128;i++){u32*r=w+(g*16+(i>>3))*O+B*128;int sh=4*(i&7);
   for(int j=0;j<128;j+=8)for(int k=0;k<8;k++){u32 y=x[k];const E&e=t[j+k][y&4095];r[j+k]|=e.s<<sh;y=e.f*(y>>12)+e.b;
     u16 n;memcpy(&n,z,2);u32 m=y<65536;x[k]=m?(y<<16|n):y;z+=2*m;}}}}
// F16 procedente de BF16: 9 bits altos por rANS, 4 en crudo, 3 bajos solo si exponente 0
int64_t encf(const u16*v,int64_t n,u8*out){std::vector<u64> c(512);for(int64_t i=0;i<n;i++)c[v[i]>>7]++;
 std::vector<u16> f(512),a(512);norma(c.data(),512,f.data());int s=0;for(int i=0;i<512;i++){a[i]=s;s+=f[i];}
 u8*p=out;memcpy(p,f.data(),1024);p+=1024;const int64_t Q=16384;int64_t nb=(n+Q-1)/Q;u8*of=p;p+=4*nb;u8*base=p;std::vector<u16> z;
 for(int64_t b=0;b<nb;b++){int64_t i0=b*Q,i1=std::min(n,i0+Q);u32 off=p-base;memcpy(of+4*b,&off,4);
  for(int64_t i=i0;i<i1;i+=2){*p++=(v[i]>>3&15)|(i+1<i1?(v[i+1]>>3&15)<<4:0);}
  u32 x[8];for(auto&y:x)y=1<<16;z.clear();
  for(int64_t i=i1-1;i>=i0;i--){int q=v[i]>>7;u32&y=x[i&7];if((u64)y>=((u64)f[q]<<20)){z.push_back(y);y>>=16;}y=(y/f[q]<<12)+y%f[q]+a[q];}
  memcpy(p,x,32);p+=32;std::reverse(z.begin(),z.end());memcpy(p,z.data(),2*z.size());p+=2*z.size();
  for(int64_t i=i0;i<i1;i++){if((v[i]>>10&31)==0)*p++=v[i]&7;else if(v[i]&7)return -1;}}
 return p-out;}
void decf(const u8*in,int64_t n,u16*v){std::vector<E> T(4096);tabla((const u16*)in,512,T.data());in+=1024;const int64_t Q=16384;int64_t nb=(n+Q-1)/Q;const u8*of=in;in+=4*nb;
 for(int64_t b=0;b<nb;b++){int64_t i0=b*Q,i1=std::min(n,i0+Q);u32 off;memcpy(&off,of+4*b,4);const u8*r=in+off,*z=r+(i1-i0+1)/2;u32 x[8];memcpy(x,z,32);z+=32;
  for(int64_t i=i0;i<i1;i++){u32&y=x[i&7];const E&e=T[y&4095];v[i]=e.s<<7|(r[(i-i0)>>1]>>(4*(i&1))&15)<<3;y=e.f*(y>>12)+e.b;if(y<65536){u16 m;memcpy(&m,z,2);z+=2;y=y<<16|m;}}
  for(int64_t i=i0;i<i1;i++)if((v[i]>>10&31)==0)v[i]|=*z++;}}
// clase de grupo: 16 niveles de varianza (cuartos de octava)
void clases(const u32*w,int64_t I,int64_t O,u8*cl){for(int64_t g=0;g<I/128;g++)for(int64_t o=0;o<O;o++){int s=0;for(int i=0;i<128;i++){int d=nib(w,O,g*128+i,o)-8;s+=d*d;}
  int k=(int)std::lround(2*std::log2(s/128.0+1e-3))+0;cl[g*O+o]=std::min(15,std::max(0,k+5));}}
// sonda: mezcla logistica binaria adaptativa (longitud prequencial, sin mirar adelante). q:[I,O], c:contexto de varianza; devuelve bits
double mezcla(const u8*q,const u8*c,int64_t I,int64_t O,int usa){const int M=7;std::vector<float> P[M];for(auto&v:P)v.assign(1<<20,0.f);std::vector<u16> Nn[M];for(auto&v:Nn)v.assign(1<<20,0);
 std::vector<float> W(16*(M+1),0.f);for(int i=0;i<16;i++)W[i*(M+1)]=1;double tot=0;
 std::vector<int> mx(O,0);
 for(int64_t i=0;i<I;i++){if(i%128==0)std::fill(mx.begin(),mx.end(),0);for(int64_t o=0;o<O;o++){int s=q[i*O+o],k=c[i*O+o]&63;int a=i?q[(i-1)*O+o]:8,b=o?q[i*O+o-1]:8,a2=i>1?q[(i-2)*O+o]:8,b2=o>1?q[i*O+o-2]:8;
  int pos=(i%128)>>4;u32 h[M]={(u32)k,(u32)(k<<4|a),(u32)(k<<4|b),(u32)(a<<8|b<<4|a2),(u32)(b<<4|b2),(u32)(k<<8|mx[o]<<4|pos),(u32)(k<<8|std::abs(a-8)<<4|std::abs(b-8))};
  int nodo=1;for(int bt=3;bt>=0;bt--){int y=s>>bt&1;float st[M],d=0;float*w=&W[nodo*(M+1)];float*pp[M];u16*nn[M];
   for(int m=0;m<(usa?M:1);m++){u32 id=(h[m]<<4|nodo)&((1<<20)-1);pp[m]=&P[m][id];nn[m]=&Nn[m][id];st[m]=*pp[m];d+=w[m]*st[m];}
   float p=1/(1+std::exp(-d));p=std::min(.9999f,std::max(.0001f,p));tot-=std::log2(y?p:1-p);float er=y-p;
   for(int m=0;m<(usa?M:1);m++){if(usa)w[m]+=.0015f*er*st[m];float pm=1/(1+std::exp(-*pp[m]));int n=++*nn[m];if(n>60000)*nn[m]=60000;float v=std::max(pm*(1-pm),.002f);*pp[m]+=(y-pm)/(v*(n+1.5f));*pp[m]=std::min(9.f,std::max(-9.f,*pp[m]));}
   nodo=nodo*2+y;}
  mx[o]=std::max(mx[o],std::abs(s-8));}}return tot;}
}
