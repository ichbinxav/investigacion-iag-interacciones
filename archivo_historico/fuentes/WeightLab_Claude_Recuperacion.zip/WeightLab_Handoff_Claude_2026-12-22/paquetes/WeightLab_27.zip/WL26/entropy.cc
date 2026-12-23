// Four interleaved byte-rANS states, one static distribution per column.
// All data in the stream are little-endian. Format described in rans.py.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <queue>
#include <cmath>
#include <stdexcept>
#include <memory>
#include <cstring>

namespace {
using U=uint32_t;
using Z=uint64_t;
using B=uint8_t;
using Bytes=std::vector<B>;
constexpr U L=1u<<23;
constexpr int MAXV=10000;
constexpr U WIDTH=2*MAXV+1;
void check(bool b) { if(!b)throw std::runtime_error("invalid rANS stream or values"); }
void put(Bytes& a,Z v,int n) { for(int i=0;i<n;++i){a.push_back(B(v));v>>=8;} }
struct Reader {
    const B *p,*end;
    Z get(int n){check(end-p>=n);Z t=0;for(int i=0;i<n;++i)t|=Z(*p++)<<(8*i);return t;}
    int s16(){int x=int(get(2));return x>=32768?x-65536:x;}
};
struct Symbol {
    U f,start;
    int16_t value;
};
struct Enc {
    U threshold,f,start,mul,shift;
    void init(U a,U b,int bits){
        f=a;start=b;threshold=(L>>bits)*256*f;
        // Exact unsigned division for x < 2^31. Reciprocal rounds up.
        shift=31;
        while((1u<<(shift-31))<f)++shift;
        mul=U(((Z(1)<<shift)+f-1)/f);
    }
    inline void encode(U& x,Bytes& buf,int bits)const{
        if(x>=threshold){
            buf.push_back(B(x));x>>=8;
            if(x>=threshold){buf.push_back(B(x));x>>=8;}
        }
        const U q=U((Z(x)*mul)>>shift);
        x+=q*((1u<<bits)-f)+start;
    }
};
struct Hist {
    std::vector<Z> h;
    int lo=MAXV,hi=-MAXV;
    U count=0;
    Hist():h(WIDTH,0){}
    void add(int v){check(v>=-MAXV&&v<=MAXV);lo=std::min(v,lo);hi=std::max(v,hi);count+=h[v+MAXV]++==0;}
    void table(Bytes& buf,Enc* t,Z n,int bits){
        U tot=1u<<bits,span=U(hi-lo+1);
        std::vector<U> f(span);
        int delta=int(tot);
        for(U j=0;j<span;++j)if(Z m=h[lo+MAXV+j]){
            f[j]=std::max(1u,U(m*tot/n));delta-=int(f[j]);
        }
        // Distribute spare counts by marginal coding gain. If the floor of
        // one count per observed symbol overfills, reverse the adjustment.
        if(delta){
            const int d=delta>0?1:-1;
            std::priority_queue<std::pair<double,U>> q;
            auto add=[&](U j){
                if(f[j] && (d>0||f[j]>1))
                    q.emplace(double(h[lo+MAXV+j])*std::log1p(double(d)/f[j]),j);
            };
            for(U j=0;j<span;++j)add(j);
            while(delta){check(!q.empty());U j=q.top().second;q.pop();f[j]+=d;delta-=d;add(j);}
        }
        const bool sparse=(span>2*count);
        put(buf,sparse?(0x8000|count):span,2);
        if(!sparse)put(buf,uint16_t(lo),2);
        U s=0,k=0;
        for(U j=0;j<span;++j){
            if(sparse && !f[j])continue;
            int v=lo+int(j);
            if(sparse)put(buf,uint16_t(v),2);
            if(++k<(sparse?count:span))put(buf,f[j],2);
            if(f[j])t[v+MAXV].init(f[j],s,bits);
            s+=f[j];
        }
        check(s==tot);
    }
};
template<int bits>
void encode_all(Bytes& buf,const int16_t* a,Z n,U c,std::vector<Hist>& h){
    std::vector<Enc> t(size_t(c)*WIDTH);
    for(U j=0;j<c;++j) h[j].table(buf,&t[j*WIDTH],n,bits);
    const size_t head=buf.size();
    buf.reserve(head+(n*c)*5/8+64);
    U x[4]={L,L,L,L};
    size_t i=n*c;
    if(c==1){
        while(i){--i;t[int(a[i])+MAXV].encode(x[i&3],buf,bits);}
    } else {
        for(Z row=n;row--;){
            for(U j=c;j--;){--i;t[j*WIDTH+(int(a[i])+MAXV)].encode(x[i&3],buf,bits);}
        }
    }
    std::reverse(buf.begin()+head,buf.end());
    for(U v:x)put(buf,v,4);
}
template<int bits>
void decode_all(Reader& r,int16_t* out,Z n,U c){
    const U tot=1u<<bits;
    std::vector<Symbol> t(size_t(c)*tot);
    for(U j=0;j<c;++j){
        U h=U(r.get(2)),m=h&32767;bool sparse=(h>>15);
        check(m&&m<=WIDTH);
        int v=sparse?-MAXV-1:r.s16()-1;
        U s=0;
        for(U k=0;k<m;++k){
            int next=sparse?r.s16():v+1;
            check(next>=-MAXV&&next<=MAXV&&next>v);v=next;
            U f=k+1==m?tot-s:U(r.get(2));
            check(s<tot && s+f<=tot && (f || (!sparse&&k&&k+1<m)));
            std::fill_n(&t[j*tot+s],f,Symbol{f,s,int16_t(v)});
            s+=f;
        }
        check(s==tot);
    }
    check(r.end-r.p>=16);
    Reader tail{r.end-16,r.end};
    r.end-=16;
    U x[4];
    for(U& v:x){v=U(tail.get(4));check(v>=L&&v<L*256u);}
    size_t i=0;
    auto one=[&](U j){
        U& v=x[i&3];
        const U b=v&(tot-1);
        const Symbol s=t[j*tot+b];
        out[i++]=s.value;
        v=s.f*(v>>bits)+b-s.start;
        if(v<L){
            check(r.p<r.end);v=v*256+*r.p++;
            if(v<L){check(r.p<r.end);v=v*256+*r.p++;}
        }
    };
    if(c==1){while(i<n)one(0);}
    else for(Z row=0;row<n;++row)for(U j=0;j<c;++j)one(j);
    check(r.p==r.end);
    for(U v:x)check(v==L);
}
}
extern "C" void* rans_encode(const int16_t* a,Z n,U c,const B** ptr,Z* length)noexcept{
    try{
        check(c>0&&c<=64&&n<(Z(1)<<46));
        std::unique_ptr<Bytes> p(new Bytes);Bytes& buf=*p;
        std::vector<Hist> h(c);
        for(Z row=0;row<n;++row)for(U j=0;j<c;++j)h[j].add(a[row*c+j]);
        int bits=14;
        for(auto& col:h)if(col.count>16384)bits=16;
        put(buf,0x31344152,4);put(buf,bits,1);put(buf,c,1);put(buf,n,8);
        if(n){if(bits==14)encode_all<14>(buf,a,n,c,h);else encode_all<16>(buf,a,n,c,h);}
        *length=buf.size();*ptr=buf.data();return p.release();
    }catch(...){return nullptr;}
}
extern "C" void rans_free(void* handle)noexcept{delete static_cast<Bytes*>(handle);}
extern "C" int rans_decode(const B* p,Z len,int16_t* out,Z n,U c)noexcept{
    try{
        Reader r{p,p+len};check(r.get(4)==0x31344152);
        int bits=int(r.get(1));check(bits==14||bits==16);
        check(c>0&&c<=64&&r.get(1)==c&&r.get(8)==n);
        if(!n){check(r.p==r.end);return 1;}
        if(bits==14)decode_all<14>(r,out,n,c);else decode_all<16>(r,out,n,c);
        return 1;
    }catch(...){return 0;}
}
