// Rivales sin memoria para elegir el mejor de 45 predictores. Mismo criterio y mismo desempate que H120.
#include <cstdint>
#include <cstring>
#include <algorithm>
using I=int32_t;
static inline int bitsz(int e){return 31-__builtin_clz(1+2*std::abs(e)-(e<0));}
static void bases(const I*d,I B[9][256]){
 for(int j=0;j<256;j++){
  int a=j%16?d[j-1]:0,b=j>=16?d[j-16]:0,c=j>=16&&j%16?d[j-17]:0,e=j>=16&&j%16!=15?d[j-15]:0;
  int p=a+b-c,x=std::abs(p-a),y=std::abs(p-b),z=std::abs(p-c);
  B[0][j]=std::clamp(p,std::min(a,b),std::max(a,b));B[1][j]=a;B[2][j]=b;B[3][j]=c;B[4][j]=e;B[5][j]=p;
  B[6][j]=x<=std::min(y,z)?a:y<=z?b:c;B[7][j]=(a+b)>>1;B[8][j]=b+e-c;
 }}
// 1) todo entero, sin podar, bucles que el compilador vectoriza
extern "C" void todo(const I*d,int n,I*ans){
 for(int k=0;k<n;k++,d+=256){
  I B[9][256];bases(d,B);int best=0,cap=1<<30,h=0;
  auto eval=[&](const I*u,const I*v,bool med){
   I s=0;
   if(!med)for(int j=0;j<256;j++){I e=d[j]-u[j];I w=1+2*(e<0?-e:e)-(e<0);s+=31-__builtin_clz(w);}
   else for(int j=0;j<256;j++){I e=d[j]-((u[j]+v[j])>>1);I w=1+2*(e<0?-e:e)-(e<0);s+=31-__builtin_clz(w);}
   if(s<cap){cap=s;best=h;}h++;};
  for(int i=0;i<9;i++)eval(B[i],B[i],false);
  for(int i=1;i<9;i++)for(int j=0;j<i;j++)eval(B[i],B[j],true);
  ans[k]=best;
 }}
// 2) recuentos. modo 0: primero-el-mejor; modo 1: cota óptima conocida (mínimo posible con ese orden)
extern "C" long long mejor_primero(const I*d,int n,int modo,I*ans){
 int A[45]={},C[45]={};long long tot=0;
 for(int i=1,z=9;i<9;i++)for(int j=0;j<i;j++,z++){A[z]=i;C[z]=j;}
 for(int k=0;k<n;k++,d+=256){
  I B[9][256];bases(d,B);static thread_local uint8_t v[45][256];
  for(int h=0;h<45;h++)for(int j=0;j<256;j++){int p=h<9?B[h][j]:(B[A[h]][j]+B[C[h]][j])>>1;v[h][j]=bitsz(d[j]-p);}
  int pr[256],o[256];for(int j=0;j<256;j++){pr[j]=v[0][j]+v[1][j]+v[2][j]+v[3][j];o[j]=j;}
  std::stable_sort(o,o+256,[&](int a,int b){return pr[a]>pr[b];});
  int s[45]={},pos[45]={};
  for(int h=0;h<4;h++){pos[h]=256;for(int j=0;j<256;j++)s[h]+=v[h][j];}
  tot+=1024;
  if(modo==0){
   while(true){int b=0;for(int h=1;h<45;h++)if(s[h]<s[b])b=h; // empate: el menor índice
    if(pos[b]==256){ans[k]=b;break;}
    s[b]+=v[b][o[pos[b]++]];tot++;}
  }else{
   int f[45],b=0;for(int h=0;h<45;h++){f[h]=0;for(int j=0;j<256;j++)f[h]+=v[h][j];if(f[h]<f[b])b=h;}
   ans[k]=b;
   for(int h=4;h<45;h++){int t=0;for(int i=0;i<256;i++){if(h!=b&&(t>f[b]||(t==f[b]&&h>b)))break;t+=v[h][o[i]];tot++;}}
  }}
 return tot;}
