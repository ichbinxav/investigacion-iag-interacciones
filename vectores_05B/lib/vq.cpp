// Cuantizadores para la prueba de vectores. Hilos: std::thread (3 por defecto).
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
#include <thread>
#include <atomic>
#include <limits>
static int NT=3; extern "C" void hilos(int n){NT=n;}
template<class F> static void par(long n,long paso,F f){std::atomic<long> k{0};std::vector<std::thread> t;for(int i=0;i<NT;i++)t.emplace_back([&]{for(;;){long a=k.fetch_add(paso);if(a>=n)break;f(a,std::min(n,a+paso));}});for(auto&x:t)x.join();}
static void had(float*a){for(int s=1;s<128;s*=2)for(int j=0;j<128;j+=2*s)for(int i=j;i<j+s;i++){float x=a[i],y=a[i+s];a[i]=x+y;a[i+s]=x-y;}}
// Rejilla general: estado p (v bits), simbolo c (b bits), entran al estado r bits de c: p'=((p<<r)|(c&(2^r-1)))&(2^v-1). Valor T[p<<b|c].
// r=1,v=2 con tabla de cosets = codec actual; r=b = "bitshift trellis" de QTIP.
struct Rejilla{int b,v,r,S,B,R;const float*T;
 // devuelve estado inicial; ini/fin=-1 libre
 int vit(const float*a,int n,float sc,int ini,int fin,uint16_t*cod,std::vector<float>&d,std::vector<float>&nd,std::vector<float>&m,std::vector<float>&Ts,std::vector<uint8_t>&hh,int marca,int*est){
  int M=S*R,F=B/R;d.resize(S);nd.resize(S);m.resize(2*M);Ts.resize((size_t)F*M);hh.resize((size_t)n*S);std::vector<int32_t> hi(S);
  for(int s=0;s<S;s++)d[s]=(ini<0||s==ini)?0:1e30f;
  for(int f=0;f<F;f++)for(int p=0;p<S;p++)for(int u=0;u<R;u++)Ts[(size_t)f*M+p*R+u]=sc*T[(p<<b)|(f<<r)|u];
  float*__restrict mm=m.data(),*__restrict dr=m.data()+M;
  for(int i=0;i<n;i++){const float x=a[i];const float*__restrict t=Ts.data();
   for(int j=0;j<M;j++){float z=x-t[j];mm[j]=z*z;}
   for(int f=1;f<F;f++){t+=M;for(int j=0;j<M;j++){float z=x-t[j];z*=z;mm[j]=z<mm[j]?z:mm[j];}}
   const float*__restrict dp=d.data();
   if(R==2)for(int p=0;p<S;p++){dr[2*p]=dp[p];dr[2*p+1]=dp[p];}else if(R==4)for(int p=0;p<S;p++){dr[4*p]=dp[p];dr[4*p+1]=dp[p];dr[4*p+2]=dp[p];dr[4*p+3]=dp[p];}else for(int p=0;p<S;p++)for(int u=0;u<R;u++)dr[p*R+u]=dp[p];
   for(int j=0;j<M;j++)mm[j]+=dr[j];
   float*__restrict N=nd.data();int32_t*__restrict H=hi.data();uint8_t*__restrict h=&hh[(size_t)i*S];
   if(R==2){const float*__restrict q=mm+S;for(int s=0;s<S;s++){H[s]=q[s]<mm[s];N[s]=q[s]<mm[s]?q[s]:mm[s];}}
   else{for(int s=0;s<S;s++){N[s]=mm[s];H[s]=0;}for(int k=1;k<R;k++){const float*__restrict q=mm+(size_t)k*S;for(int s=0;s<S;s++){H[s]=q[s]<N[s]?k:H[s];N[s]=q[s]<N[s]?q[s]:N[s];}}}
   for(int s=0;s<S;s++)h[s]=(uint8_t)H[s];
   std::swap(d,nd);
  }
  int s=fin>=0?fin:int(std::min_element(d.begin(),d.end())-d.begin());
  for(int i=n-1;i>=0;i--){if(i==marca&&est)*est=s;int w=hh[(size_t)i*S+s]*S+s,mf=0;float mz=1e38f;for(int f=0;f<F;f++){float z=a[i]-Ts[(size_t)f*M+w];z*=z;if(z<mz){mz=z;mf=f;}}cod[i]=(uint16_t)((mf<<r)|(w&(R-1)));s=w/R;}
  return s;}
 void rec(const uint16_t*c,int n,int ini,float*o){int p=ini;for(int i=0;i<n;i++){o[i]=T[(p<<b)|c[i]];p=((p<<r)|(c[i]&(R-1)))&(S-1);}}
};
static void codifica(Rejilla&q,const float*a,int n,float s0,int refina,int cola,uint16_t*mejor,float&msc,int&mini,double&merr,bool medio){
 thread_local std::vector<float>d,nd,m,bb;thread_local std::vector<uint8_t>hh;std::vector<uint16_t>c(n),c2(n);std::vector<float>o(n),ar(n);
 float sc=s0;merr=1e300;msc=0;mini=0;std::fill(mejor,mejor+n,0);
 // cola=1: 'refina' pasadas libres de una sola Viterbi para afinar la escala y una pasada circular final (Alg. 4 de QTIP: 2 Viterbi) con escala cerrada
 for(int it=0;it<=refina;it++){ if(!(sc>0))sc=0;int ini=0;bool ult=it==refina;
  if(cola){if(ult){for(int i=0;i<n;i++)ar[i]=a[(i+n/2)%n];int e=0;q.vit(ar.data(),n,sc,-1,-1,c2.data(),d,nd,m,bb,hh,n-1-n/2,&e);ini=e;q.vit(a,n,sc,ini,ini,c.data(),d,nd,m,bb,hh,-1,nullptr);}
   else ini=q.vit(a,n,sc,-1,-1,c.data(),d,nd,m,bb,hh,-1,nullptr);}
  else q.vit(a,n,sc,0,-1,c.data(),d,nd,m,bb,hh,-1,nullptr);
  q.rec(c.data(),n,ini,o.data());float dot=0,rr=0,err=0;for(int i=n-1;i>=0;i--){dot+=a[i]*o[i];rr+=o[i]*o[i];}
  float nx=std::max(0.f,dot/std::max(rr,1e-20f));if(medio)nx=(float)(_Float16)nx; if(cola&&ult&&medio)sc=nx;
  for(int i=n-1;i>=0;i--){float z=a[i]-sc*o[i];err+=z*z;}
  if(!cola||ult){if(err<merr){merr=err;msc=sc;mini=ini;std::copy(c.begin(),c.end(),mejor);}if(!cola&&nx==sc)break;}sc=nx;}
}
// codec por grupos de 128: 16b bytes de simbolos + 2 de escala. cola=1: rejilla circular (estado inicial = final, sin bytes extra)
extern "C" void rejilla(const float*x,float*y,long n,int b,int v,int r,const float*T,const float*sg,unsigned char*by,int refina,int cola,int rota){
 par(n/128,64,[&](long g0,long g1){Rejilla q{b,v,r,1<<v,1<<b,1<<r,T};float a[128],o[128];uint16_t c[128];
  for(long g=g0;g<g1;g++){float ss=0;for(int i=0;i<128;i++){a[i]=x[128*g+i]*(rota?sg[i]:1);ss+=a[i]*a[i];}if(rota)had(a);else ss/=128;
   float sc=(float)(_Float16)sqrtf(ss),ms;int ini;double e;codifica(q,a,128,sc,refina,cola,c,ms,ini,e,true);q.rec(c,128,ini,o);
   if(by){auto*w=by+g*(16*b+2);_Float16 h=(_Float16)ms;std::memcpy(w,&h,2);std::memset(w+2,0,16*b);for(int i=0;i<128;i++){int off=i*b;unsigned W=(unsigned)c[i]<<(off%8);w[2+off/8]|=W&255;if(off%8+b>8)w[3+off/8]|=W>>8;}}
   for(int i=0;i<128;i++)o[i]*=ms;if(rota)had(o);for(int i=0;i<128;i++)y[128*g+i]=o[i]*(rota?sg[i]/128.f:1.f);}});
}
// Fuente larga con escala fija 1 (para aprender tablas y para la variante de escala unica): secuencias de 128, devuelve ventana asignada
extern "C" double rejilla_fija(const float*x,float*y,long n,int len,int b,int v,int r,const float*T,int cola,float sc,int32_t*vent){
 std::vector<double> es(n/len);par(n/len,64,[&](long g0,long g1){Rejilla q{b,v,r,1<<v,1<<b,1<<r,T};std::vector<uint16_t>c(len);std::vector<float>o(len);
  for(long g=g0;g<g1;g++){float ms;int ini;double e;codifica(q,x+g*len,len,sc,0,cola,c.data(),ms,ini,e,false);es[g]=e;int p=ini;for(int i=0;i<len;i++){int w=(p<<b)|c[i];if(vent)vent[g*len+i]=w;if(y)y[g*len+i]=sc*T[w];p=((p<<r)|(c[i]&((1<<r)-1)))&((1<<v)-1);}}});
 double s=0;for(double e:es)s+=e;return s/n;}
// ---------- E8P: 256 vectores absolutos S (8), paridad por vector (signo del producto que cuadra), desplazamiento +-1/4; segunda etapa opcional por fuerza bruta
static float e8p1(const float*x,const float*S,float*o,int*cod){ // vecino mas cercano exacto, x en unidades de red
 float mej=1e30f;for(int h=0;h<2;h++){float t=h?-.25f:.25f,z[8],az[8];int neg=0;float n0=0;for(int i=0;i<8;i++){z[i]=x[i]-t;az[i]=fabsf(z[i]);if(z[i]<0)neg|=1<<i;n0+=z[i]*z[i];}
  for(int k=0;k<256;k++){const float*s=S+9*k;float c=n0,mn=1e30f;int im=0;for(int i=0;i<8;i++){float p=az[i]*s[i];c+=s[i]*s[i]-2*p;if(p<mn){mn=p;im=i;}}
   int par_=(__builtin_popcount(neg)&1)!=(int)s[8];if(par_)c+=4*mn;if(c<mej){mej=c;int sg=neg^(par_?1<<im:0);if(cod)*cod=k|(sg<<8)|(h<<16);for(int i=0;i<8;i++)o[i]=((sg>>i&1)?-s[i]:s[i])+t;}}}
 return mej;}
static void e8q(const float*x,int etapas,const float*S,const float*C2,float rel,float*o){ // x ya normalizado
 e8p1(x,S,o,nullptr);if(etapas==1)return;float z[8];for(int i=0;i<8;i++)z[i]=(x[i]-o[i])/rel;
 float q[8];if(etapas==3)e8p1(z,S,q,nullptr);else{float m=1e30f;int km=0;for(int k=0;k<256;k++){float c=0;for(int i=0;i<8;i++){float u=z[i]-C2[8*k+i];c+=u*u;}if(c<m){m=c;km=k;}}std::memcpy(q,C2+8*km,32);}
 for(int i=0;i<8;i++)o[i]+=rel*q[i];}
extern "C" void e8_plano(const float*x,float*y,long n,int etapas,const float*S,const float*C2,float rel,float sc){par(n/8,4096,[&](long a,long e){float z[8],o[8];for(long g=a;g<e;g++){for(int i=0;i<8;i++)z[i]=x[8*g+i]/sc;e8q(z,etapas,S,C2,rel,o);for(int i=0;i<8;i++)y[8*g+i]=o[i]*sc;}});}
// E8P en el contenedor del codec: Hadamard 128 + escala FP16 por grupo, con refinado de escala. unidad = escala de red por desviacion tipica
extern "C" void e8_grupo(const float*x,float*y,long n,int etapas,const float*S,const float*C2,float rel,float unidad,const float*sg,int refina){
 par(n/128,64,[&](long g0,long g1){float a[128],z[8],o[128],best[128];for(long g=g0;g<g1;g++){float ss=0;for(int i=0;i<128;i++){a[i]=x[128*g+i]*sg[i];ss+=a[i]*a[i];}had(a);float sc=(float)(_Float16)(sqrtf(ss)*unidad),me=1e30f,ms=0;std::memset(best,0,sizeof best);
  for(int it=0;it<=refina&&sc>0;it++){float dot=0,rr=0,er=0;for(int k=0;k<16;k++){for(int i=0;i<8;i++)z[i]=a[8*k+i]/sc;e8q(z,etapas,S,C2,rel,o+8*k);}for(int i=0;i<128;i++){dot+=a[i]*o[i];rr+=o[i]*o[i];float u=a[i]-sc*o[i];er+=u*u;}if(er<me){me=er;ms=sc;std::memcpy(best,o,sizeof o);}float nx=(float)(_Float16)std::max(0.f,dot/std::max(rr,1e-20f));if(nx==sc)break;sc=nx;}
  for(int i=0;i<128;i++)best[i]*=ms;had(best);for(int i=0;i<128;i++)y[128*g+i]=best[i]*sg[i]/128;}});}
// ---------- Diccionarios aditivos (AQLM): M x 256 x 8
// haz: coste = |sum cb|^2 - 2 <t,sum cb> en la metrica del grupo. lin[m*256+k]=<t,cb>, nor[m*256+k]=|cb|^2, cr[m][m'] tabla 256x256 (m<m')
static float haz(int M,int Bm,int barr,const float*lin,const float*nor,const float*cr,uint8_t*cod){
 struct E{float c;uint8_t k[8];};auto cruz=[&](int m,int q)->const float*{return cr+(size_t)(m*M+q)*65536;};
 std::vector<E>h,nw;h.push_back({0,{0}});std::vector<std::pair<float,int>>cand;std::vector<float>acc(256);
 auto expande=[&](int m,int mfijos,bool resto){cand.clear();for(size_t e=0;e<h.size();e++){float base=h[e].c;for(int k=0;k<256;k++)acc[k]=nor[m*256+k]-2*lin[m*256+k];
   float quit=0;for(int q=0;q<mfijos;q++)if(q!=m){const float*t=cruz(m,q);int kq=h[e].k[q];const float*fila=t+(size_t)kq*256;for(int k=0;k<256;k++)acc[k]+=2*fila[k];}
   if(resto)quit=acc[h[e].k[m]];float lim=cand.size()>=(size_t)Bm?cand.front().first:1e30f;
   for(int k=0;k<256;k++){float c=base-quit+acc[k];if(c<lim){if(cand.size()>=(size_t)Bm){std::pop_heap(cand.begin(),cand.end());cand.pop_back();}cand.push_back({c,int(e*256+k)});std::push_heap(cand.begin(),cand.end());if(cand.size()>=(size_t)Bm)lim=cand.front().first;}}}
  nw.clear();std::sort(cand.begin(),cand.end());for(auto&p:cand){E z=h[p.second/256];z.c=p.first;z.k[m]=p.second%256;bool dup=false;if(resto)for(auto&w:nw)if(!std::memcmp(w.k,z.k,M)){dup=true;break;}if(!dup)nw.push_back(z);}h.swap(nw);};
 for(int m=0;m<M;m++)expande(m,m,false);for(int s=0;s<barr;s++)for(int m=0;m<M;m++)expande(m,M,true);
 std::memcpy(cod,h[0].k,M);return h[0].c;}
static void tablas(int M,const float*CB,const float*G,float*nor,float*cr){ // G 8x8; cruz(m,q)[kq*256+k]=cb_q[kq]' G cb_m[k]
 std::vector<float>GC((size_t)M*256*8);for(int i=0;i<M*256;i++)for(int a=0;a<8;a++){float s=0;for(int c=0;c<8;c++)s+=G[a*8+c]*CB[i*8+c];GC[i*8+a]=s;}
 for(int i=0;i<M*256;i++){float s=0;for(int a=0;a<8;a++)s+=GC[i*8+a]*CB[i*8+a];nor[i]=s;}
 for(int m=0;m<M;m++)for(int q=0;q<M;q++)if(q!=m){float*t=cr+(size_t)(m*M+q)*65536;for(int kq=0;kq<256;kq++){const float*g=&GC[((size_t)q*256+kq)*8];for(int k=0;k<256;k++){const float*c=CB+((size_t)m*256+k)*8;float s=0;for(int a=0;a<8;a++)s+=g[a]*c[a];t[kq*256+k]=s;}}}}
// asignacion con peso diagonal por columna. X filas x cols ya dividido por escala de fila. seg[c]: diccionario de cada grupo de columnas
extern "C" void aq_diag(const float*X,int R,int C,const float*w,int M,const float*CB,const int32_t*seg,int Bm,int barr,uint8_t*cod){int G=C/8;
 par(G,1,[&](long g0,long g1){std::vector<float>cr((size_t)M*M*65536),nor(M*256),lin(M*256),CW(M*256*8);for(long g=g0;g<g1;g++){const float*cb=CB+(size_t)seg[g]*M*2048;float D[64]={0};for(int i=0;i<8;i++)D[i*9]=w[g*8+i];tablas(M,cb,D,nor.data(),cr.data());for(int i=0;i<M*2048;i++)CW[i]=cb[i]*w[g*8+i%8];
  for(int r=0;r<R;r++){const float*x=X+(size_t)r*C+g*8;for(int i=0;i<M*256;i++){float s=0;for(int a=0;a<8;a++)s+=x[a]*CW[i*8+a];lin[i]=s;}haz(M,Bm,barr,lin.data(),nor.data(),cr.data(),cod+((size_t)r*G+g)*M);}}});}
// asignacion con H completa: descenso ciclico por grupos de columnas (pasadas); todas las filas en paralelo. Wq: reconstruccion actual (entra y sale)
extern "C" void aq_H(const float*W,float*Wq,const float*s,int R,int C,const float*H,int M,const float*CB,const int32_t*seg,int Bm,int barr,int pasadas,uint8_t*cod){int G=C/8;
 std::vector<float>cr((size_t)M*M*65536),nor(M*256),g_((size_t)R*C,0.f);
 par(R,8,[&](long a,long e){for(long r=a;r<e;r++){float*g=&g_[(size_t)r*C];for(int i=0;i<C;i++){float x=W[r*C+i]-Wq[r*C+i];if(x!=0){const float*h=H+(size_t)i*C;for(int j=0;j<C;j++)g[j]+=x*h[j];}}}});
 for(int p=0;p<pasadas;p++)for(int g=0;g<G;g++){const float*cb=CB+(size_t)seg[g]*M*2048;float D[64];for(int i=0;i<8;i++)for(int j=0;j<8;j++)D[i*8+j]=H[(size_t)(g*8+i)*C+g*8+j];tablas(M,cb,D,nor.data(),cr.data());
  par(R,16,[&](long a,long e){std::vector<float>lin(M*256);for(long r=a;r<e;r++){float*q=Wq+(size_t)r*C,*gr=&g_[(size_t)r*C];float b[8],v[8];
   for(int i=0;i<8;i++){float z=gr[g*8+i];for(int j=0;j<8;j++)z+=D[i*8+j]*q[g*8+j];b[i]=z/s[r];}
   for(int i=0;i<M*256;i++){float z=0;for(int j=0;j<8;j++)z+=b[j]*cb[i*8+j];lin[i]=z;}
   uint8_t*k=cod+((size_t)r*G+g)*M;haz(M,Bm,barr,lin.data(),nor.data(),cr.data(),k);
   for(int i=0;i<8;i++){float z=0;for(int m=0;m<M;m++)z+=cb[((size_t)m*256+k[m])*8+i];v[i]=z*s[r];}
   for(int i=0;i<8;i++){float dq=q[g*8+i]-v[i];if(dq!=0){const float*h=H+(size_t)(g*8+i)*C;for(int j=0;j<C;j++)gr[j]+=dq*h[j];}q[g*8+i]=v[i];}}});}}
