"""Generar la variante progresiva desde XI conservando su aritmética dirigida."""
from pathlib import Path
s=Path('../interacciones_cero_xi/filtro.cpp').read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('uint8_t c[256];','uint8_t c[192]{};')
sub('struct Index {','struct Tail { uint64_t bits[8]{}; double err,norm; int correction; };\nstruct Index {')
sub('std::vector<Code> codes;', 'std::vector<Tail> tail;std::vector<Code> codes;')
sub('n(size),codes','n(size),tail(size-K),codes')
sub('int sum=0,sum2=0;double err=0;', 'int sum=0,sum2=0;double err=0; auto &f=tail[p];int sq4=0,cor=0;double e4=0;')
sub('''    if(j<256)code.c[j]=nib;else code.c[j-256]|=nib<<4;
    int q=2*nib-15;sum+=q;sum2+=q*q;
    double t=-double(s)*q;''','''    int a3=nib>>1;
    code.c[j%128]|=(a3&3)<<(2*(j/128));
    code.c[128+j%64]|=(a3>>2)<<(j/64);
    f.bits[j/64]|=uint64_t(nib&1)<<(j%64);
    int q4=2*nib-15;cor+=2*(nib&1)-1;sq4+=q4*q4;
    double u4=-double(s)*q4;
    e4=add(e4,max(sq(add<RD>(L[j],u4)),sq(add(H[j],u4))));
    int q=2*a3-7;sum+=q;sum2+=q*q;
    double t=-2.*s*q;''')
sub('r.scale[k]=s;', 'f.correction=128*cor;f.norm=mul(s,root(sq4));f.err=root(e4);r.qnorm[k]*=2;r.scale[k]=2.*s;')
s=s[:s.index(' auto m=_mm512_set1_epi8')]+''' auto acc=_mm512_setzero_si512();
 auto hi=_mm512_load_si512(q.c+128);
 #pragma GCC unroll 8
 for(int j=0;j<8;j++){
    auto w=_mm512_load_si512(q.c+64*(j%2));
    auto lo=_mm512_srli_epi16(w,2*(j/2))&_mm512_set1_epi8(3);
    auto bit=_mm512_slli_epi16(_mm512_srli_epi16(hi,j)&_mm512_set1_epi8(1),2);
    acc=_mm512_dpbusd_epi32(acc,_mm512_load_si512(v+j*64),lo|bit);
 }
''' +s[s.index(' return 2*_mm512_reduce'): ]
sub('int scanned=0,full=K;', 'int scanned=0,full=K;out[6]=0;')
sub('out[5]=p->n;', 'out[5]=p->n;out[6]=0;')
sub('-15*sum','-7*sum')
sub('    int id=r.id[k];','''    const auto &last=p->tail[t+k];out[6]++;
    auto ac=_mm512_setzero_si512();
    for(int j=0;j<8;j++)
      ac=_mm512_dpbusd_epi32(ac,_mm512_load_si512(z+64*j),_mm512_maskz_set1_epi8(last.bits[j],1));
    int q4=2*scores[k]+2*_mm512_reduce_add_epi32(ac)-sum-last.correction;
    double hi4=add(offset,mul(h,h<0?r.lo[k]:r.hi[k]));
    hi4=add(hi4,mul(mul(step,q4),r.scale[k]*.5));
    hi4=add(hi4,add(mul(norm,last.err),mul(err,last.norm)));
    if(hi4<top.floor())continue;
    int id=r.id[k];''')
Path('xii.cpp').write_text(s)
