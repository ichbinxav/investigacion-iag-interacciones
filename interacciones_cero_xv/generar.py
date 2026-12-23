from pathlib import Path
src=Path('../interacciones_cero_xiv/xiv.cpp').read_text()
s=src[:src.index('extern "C" int runxi')]
s=s.replace('uint8_t c[256]','int8_t c[512]')
s=s[:s.index('   float s=float(root')]+'''   double peak=0;
   for(int j=0;j<N;j++)peak=max(peak,max(std::abs(L[j]),std::abs(H[j])));
   float s=float(peak/127);
   int sum=0,sum2=0;double err=0;
   for(int j=0;j<N;j++){
    int q=s?int(std::clamp(std::nearbyint(H[j]/s),-127.,127.)):0;
    code.c[j]=q;sum+=q;sum2+=q*q;
''' + s[s.index('    double t=-double(s)*q;'):]
s=s[:s.index('inline int dot')]+s[s.index('void save'):]
s+='''struct State {
 xi::Top top;
 double h,offset,step,err,norm,a1,a2;
 int limit;
 alignas(64) uint8_t bytes[N];
 void cut(const Index *p,int start){
   int l=start/256,r=(limit+255)/256;
   while(l<r){
    int mid=(l+r)/2;
    if(p->suffix[mid].upper(h,offset,a1,a2)<top.floor())r=mid;
    else l=mid+1;
   }
   limit=std::min(limit,256*l);
 }
 bool init(const Index* p,const float*x){
''' +src[src.index(' double h0='):src.index(' if(direct)')].replace('return -2','return false').replace('double h=','h=')+src[src.index(' for(int i=0;i<K;i++)top'):src.index(' int scanned=')].replace('norm=0,mx=0,offset=0,','mx=0,').replace(' alignas(64) uint8_t z[N];',' auto z=bytes;').replace('double step=mx?mx/127:1,err=0;', 'step=mx?mx/127:1;err=0;')
s+='''
 a1=root(sub[0]);a2=root(sub[1]);limit=p->n-K;
 cut(p,0);return true;
 }
};
'''
s+=Path('lote.inc').read_text()
Path('xv.cpp').write_text(s)
