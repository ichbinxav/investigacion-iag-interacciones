// Rivales del cociente H71/H74. Incluye las estructuras del autor (goal.cpp) sin tocarlas.
#define main goalmain
#include "goal.cpp"
#undef main
#include <cstdint>
#include <cstring>
struct W2{World w;int hidden;};
W2 mk(int kind,int dup,uint32_t seed){ // kind 0 mapa16, 1 rejilla25, 2 rejilla225 con metas de una casilla
 mt19937 r(seed);auto rr=[&](int n){return int(uint64_t(r())*n>>32);};
 int k=kind==0?16:kind==1?25:225,sd=kind==1?5:15;vector<array<int,4>> b(k);vector<int> col(k);
 int dx[]={1,-1,0,0},dy[]={0,0,1,-1};
 for(int i=0;i<k;i++)for(int a=0;a<4;a++)b[i][a]=kind==0?rr(k):max(0,min(sd-1,i%sd+dx[a]))+sd*max(0,min(sd-1,i/sd+dy[a]));
 if(kind<2)for(int&c:col)c=rr(3);else{fill(col.begin(),col.end(),2);int p=rr(k),q=rr(k);while(q==p)q=rr(k);col[p]=0;col[q]=1;}
 int n=k*dup;vector<int> lab(n);iota(lab.begin(),lab.end(),0);for(int i=n-1;i;i--)swap(lab[i],lab[rr(i+1)]);
 W2 o;o.hidden=k;o.w.n=n;o.w.t.resize(n);
 for(int i=0;i<k;i++)for(int j=0;j<dup;j++){auto&x=o.w.t[lab[i*dup+j]];for(int a=0;a<4;a++)x[a]=lab[b[i][a]*dup+rr(dup)];x[4]=col[i];}
 for(int i=0;i<200000;i++)o.w.q.push_back({rr(n),rr(kind==2?2:3)});return o;}
// refinamiento exacto rapido: claves de 64 bits exactas y tabla abierta
struct Fast{vector<int> c;vector<A> t;int rounds=0;
 Fast(const World&w){int n=w.n;c.resize(n);vector<int> d(n);for(int i=0;i<n;i++)c[i]=w.t[i][4];int m=1;while(m<2*n)m*=2;int sh=64-__builtin_ctz(m);
  vector<uint64_t> K(m);vector<int> V(m,-1);vector<int> used;used.reserve(n);int cnt=3,last=0;
  auto id=[&](uint64_t k,int&z){uint32_t h=(k*11400714819323198485ull)>>sh;while(V[h]>=0&&K[h]!=k)h=(h+1)&(m-1);if(V[h]<0){V[h]=z++;K[h]=k;used.push_back(h);}return V[h];};
  auto clr=[&]{for(int h:used)V[h]=-1;used.clear();};
  while(true){rounds++;int z=0;
   if(cnt<4096){for(int i=0;i<n;i++){auto&x=w.t[i];uint64_t k=c[i];for(int a=0;a<4;a++)k=k<<12|unsigned(c[x[a]]);d[i]=id(k,z);}clr();}
   else{for(int i=0;i<n;i++)d[i]=c[i];for(int a=0;a<4;a++){z=0;for(int i=0;i<n;i++)d[i]=id(uint64_t(d[i])<<32|unsigned(c[w.t[i][a]]),z);clr();}}
   c.swap(d);cnt=z;if(z==last)break;last=z;}
  t.resize(cnt);vector<char> ok(cnt,0);for(int i=0;i<n;i++)if(!ok[c[i]]){ok[c[i]]=1;A a;for(int j=0;j<4;j++)a[j]=c[w.t[i][j]];a[4]=w.t[i][4];t[c[i]]=a;}
 }};
struct Compact{const vector<A>&t;int n;vector<int> off;vector<uint32_t> adj,q;vector<uint8_t> act[3];bool built=false;
 Compact(const vector<A>&t):t(t),n(t.size()){}
 void build(){off.assign(n+1,0);adj.resize(4*n);q.resize(n);for(auto&a:t)for(int j=0;j<4;j++)++off[a[j]];int s=0;for(int i=0;i<=n;i++){s+=off[i];off[i]=s;}
  for(int i=n-1;i>=0;i--)for(int a=3;a>=0;a--)adj[--off[t[i][a]]]=uint32_t(i)<<2|a;built=true;}
 void goal(int g){if(!built)build();auto&z=act[g];z.assign(n,255);int e=0;for(int i=0;i<n;i++)if(t[i][4]==g){z[i]=4;q[e++]=i;}
  for(int i=0;i<e;i++)for(int h=off[q[i]];h<off[q[i]+1];h++){uint32_t y=adj[h]>>2;if(z[y]==255){z[y]=adj[h]&3;q[e++]=y;}}}};
struct Out{double us;long sum;};
template<class F> void loopq(const World&w,int Q,long&sum,F f){for(int i=0;i<Q;i++)sum+=f(w.q[i].first,w.q[i].second,i);}
Out go(const World&w,int mode,int Q){auto t0=C::now();long sum=0;
 if(mode==0||mode==1){Table t(w,mode==1);Paths p(t);loopq(w,Q,sum,[&](int s,int g,int){int y=t.c[s];int d=p.distance[y][g];if(d<0)return -1;for(int h=0;h<d;h++){int a=p.actions[y][g];s=w.t[s][a];y=t.t[y][a];}if(w.t[s][4]!=g)abort();return d;});}
 else if(mode==2){vector<int> mark(w.n,-1),par(w.n),ac(w.n),q(w.n);loopq(w,Q,sum,[&](int s,int g,int i){ // BFS directa, meta al generar
   if(w.t[s][4]==g)return 0;int e=0;q[e++]=s;mark[s]=i;for(int h=0;h<e;h++){int x=q[h];for(int a=0;a<4;a++){int z=w.t[x][a];if(mark[z]==i)continue;mark[z]=i;par[z]=x;ac[z]=a;
     if(w.t[z][4]==g){uint8_t word[4096];int L=0;for(int v=z;v!=s;v=par[v])word[L++]=ac[v];int y=s;for(int j=L;j--;)y=w.t[y][word[j]];if(w.t[y][4]!=g)abort();return L;}q[e++]=z;}}return -1;});}
 else if(mode==3||mode==4){Compact p(w.t);if(mode==3)for(int g=0;g<3;g++)p.goal(g);loopq(w,Q,sum,[&](int s,int g,int){auto&z=p.act[g];if(z.empty())p.goal(g);int d=0,a=z[s];if(a==255)return -1;while(a!=4){s=w.t[s][a];a=z[s];d++;}if(w.t[s][4]!=g)abort();return d;});}
 else if(mode==5){Fast f(w);Compact p(f.t);loopq(w,Q,sum,[&](int s,int g,int){auto&z=p.act[g];if(z.empty())p.goal(g);int y=f.c[s],d=0,a=z[y];if(a==255)return -1;while(a!=4){s=w.t[s][a];y=f.t[y][a];a=z[y];d++;}if(w.t[s][4]!=g)abort();return d;});}
 return {chrono::duration<double,micro>(C::now()-t0).count(),sum};}
int main(int c,char**v){string what=v[1];int kind=atoi(v[2]),dup=atoi(v[3]),s0=atoi(v[4]),ns=atoi(v[5]);
 if(what=="frag"){cout<<"kind,dup,seed,m,estados,clases_autor,clases_rapido\n";for(int s=s0;s<s0+ns;s++)for(int m:{0,1,2,5,10,50}){auto o=mk(kind,dup,s);mt19937 r(s*7+m);for(int j=0;j<m;j++)o.w.t[r()%o.w.n][r()%4]=r()%o.w.n;Table t(o.w,true);Fast f(o.w);if(f.t.size()!=t.t.size())abort();cout<<kind<<','<<dup<<','<<s<<','<<m<<','<<o.w.n<<','<<t.t.size()<<','<<f.t.size()<<'\n';}return 0;}
 cout<<"kind,dup,seed,Q,modo,us,suma,clases\n";
 for(int s=s0;s<s0+ns;s++){auto o=mk(kind,dup,s);int cl=Fast(o.w).t.size();for(int Q:{50,1000,20000,200000}){long ref=0;vector<double> tm[6];vector<long> S(6);
  for(int r=-1;r<5;r++)for(int j=0;j<6;j++){int m=(j+r+s+6)%6;int QQ=m==2?min(Q,1000):Q;auto x=go(o.w,m,QQ);S[m]=x.sum;if(r>=0)tm[m].push_back(x.us*Q/QQ);}
  for(int m=0;m<6;m++){if(m!=2&&S[m]!=S[0])abort();if(m==2&&Q<=1000&&S[2]!=S[0])abort();sort(tm[m].begin(),tm[m].end());cout<<kind<<','<<dup<<','<<s<<','<<Q<<','<<m<<','<<tm[m][2]<<','<<S[m]<<','<<cl<<'\n';}}}
}
