// Rival reforzado de H66-B. Compilar con -DLAB='"ruta/lab.cpp"'
#define main benchmain
#include LAB
#undef main
#include <set>
#include <array>
struct Flat{ // indice plano: puntero al padre en vez de una cadena por estado
 struct N{P p;int par;int m;};vector<N> a;vector<int> h;const World&v;int sh;mutable vector<N> q;
 int slot(P x)const{size_t i=(uint64_t(_mm_cvtsi128_si64(x))*11400714819323198485ull)>>sh;while(h[i]>=0&&!eq(a[h[i]].p,x))i=(i+1)&(h.size()-1);return i;}
 Flat(const World&v,int cap):v(v){int z=2,b=1;while(z<2*cap){z*=2;b++;}h.assign(z,-1);sh=64-b;a.reserve(cap);a.push_back({I,-1,-1});h[slot(I)]=0;
  for(int j=0;j<(int)a.size()&&(int)a.size()<cap;j++)for(int m=0;m<6&&(int)a.size()<cap;m++){if((a[j].m^1)==m&&j)continue;P y=mul(a[j].p,v.g[m]);int i=slot(y);if(h[i]<0){h[i]=a.size();a.push_back({y,j,m});}}
  q.reserve(4096);}
 int solve(P t)const{ // busca, ejecuta desde cero y comprueba
  unsigned char w[128];int k=0,f=h[slot(t)],e=-1,last=-1;
  if(f<0){q.clear();q.push_back({t,-1,-1});for(size_t j=0;f<0;j++){if(j>=q.size()||j>3000000)throw runtime_error("sin ruta");for(int m=0;m<6;m++){if(j&&(q[j].m^1)==m)continue;P z=mul(q[j].p,v.g[m^1]);int s=h[slot(z)];if(s>=0){f=s;e=j;last=m;break;}q.push_back({z,(int)j,m});}}}
  for(int i=f;i>0;i=a[i].par)w[k++]=a[i].m;
  P y=I;int n=k;while(k)y=mul(y,v.g[w[--k]]);
  if(e>=0){y=mul(y,v.g[last]);n++;for(int i=e;i>0;i=q[i].par){y=mul(y,v.g[q[i].m]);n++;}}
  if(!eq(y,t))abort();return n;}
};
Result flat(const World&v,int cap){Result r;auto s=Clock::now(),cut=s;Flat f(v,cap);for(int i=0;i<50;i++){if(i==39)cut=Clock::now();int l=f.solve(v.t[i]);r.len+=l;if(i>=39)r.last+=l;}auto e=Clock::now();
 r.total=chrono::duration<double,micro>(e-s).count();r.tail=chrono::duration<double,micro>(e-cut).count();r.size=f.a.size();return r;}
int order(const World&v){Flat f(v,362880);return f.a.size();}
int main(int c,char**a){
 if(string(a[1])=="tiempo"){int st=atoi(a[2]),N=atoi(a[3]),reps=atoi(a[4]);mt19937 rng(77);cout<<"n,seed,rep,mode,total,tail,len,last,miss,entries,updates\n";
  for(int n=atoi(getenv("N"));n;n=0)for(int s=st;s<st+N;s++){World v(n,s);vector<int> ms;for(int i=5;i<c;i++)ms.push_back(atoi(a[i]));
   for(int r=-1;r<reps;r++){shuffle(ms.begin(),ms.end(),rng);for(int m:ms){auto z=m<0?flat(v,-m):run(v,m);if(r>=0)cout<<n<<','<<s<<','<<r<<','<<m<<','<<z.total<<','<<z.tail<<','<<z.len<<','<<z.last<<','<<z.miss<<','<<z.size<<','<<z.updates<<'\n';}}}}
 else{ // grupos estructurados: generadores base -> tres elementos al azar del grupo
  struct G{const char*name;int n;vector<array<int,9>> g;};
  vector<G> gs={
   {"S4xS5",9,{{1,0,2,3,4,5,6,7,8},{1,2,3,0,4,5,6,7,8},{0,1,2,3,5,4,6,7,8},{0,1,2,3,5,6,7,8,4}}},
   {"S3wrS3",9,{{1,0,2,3,4,5,6,7,8},{1,2,0,3,4,5,6,7,8},{3,4,5,0,1,2,6,7,8},{3,4,5,6,7,8,0,1,2}}},
   {"S2wrS4",8,{{1,0,2,3,4,5,6,7,8},{2,3,0,1,4,5,6,7,8},{2,3,4,5,6,7,0,1,8}}},
   {"S4wrS2",8,{{1,0,2,3,4,5,6,7,8},{1,2,3,0,4,5,6,7,8},{4,5,6,7,0,1,2,3,8}}},
   {"AGL_3_2",8,{{1,0,3,2,5,4,7,6,8},{0,2,4,6,1,3,5,7,8},{0,1,3,2,4,5,7,6,8}}},
   {"PSL_3_2",7,{{1,2,3,4,5,6,0,7,8},{0,2,1,3,6,5,4,7,8}}},
   {"AGL_2_3",9,{{1,2,0,4,5,3,7,8,6},{0,3,6,1,4,7,2,5,8},{0,1,2,4,5,3,8,6,7},{0,2,1,3,5,4,6,8,7}}}};
  cout<<"grupo,seed,orden,productos72,fallos72,fallos_todo_el_grupo\n";
  for(auto&G:gs)for(int s=0;s<40;s++){World v(G.n,1);mt19937 r(5990000+101*s);auto rnd=[&]{P x=I;for(int k=0;k<40;k++){auto&q=G.g[r()%G.g.size()];P y=I;for(int i=0;i<G.n;i++)((unsigned char*)&y)[i]=q[i];x=mul(x,y);}return x;};
   for(int j=0,t=0;j<6&&t<5000;t++){P x=rnd(),y=I;for(int i=0;i<G.n;i++)((unsigned char*)&y)[at(x,i)]=i;bool bad=eq(x,y);for(int i=0;i<j;i++)bad|=eq(x,v.g[i]);if(!bad){v.g[j++]=x;v.g[j++]=y;}}
   int o=order(v);if(o<60)continue;Flat all(v,o);for(int i=0;i<50;i++)v.t[i]=all.a[1+(i*7919u+s)%(o-1)].p;
   Factor f(v,2,true,16,true);if(!f.complete(v)){Factor g(v,2,true,48,true);if(g.size()>=f.size())f=move(g);}
   long pr=1;for(auto&l:f.levels)pr*=l.nodes.size();int m50=0,ma=0;for(auto t:v.t)m50+=f.replay(t,v)<0;for(auto&x:all.a)ma+=f.replay(x.p,v)<0;
   cout<<G.name<<','<<s<<','<<o<<','<<pr<<','<<m50<<','<<ma<<'\n';}
 }
}
