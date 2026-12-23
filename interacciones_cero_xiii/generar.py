from pathlib import Path
src=Path('../interacciones_cero_xi/filtro.cpp').read_text()
def replace(a,b):
    global src
    assert src.count(a)==1
    src=src.replace(a,b)
replace('struct Index {','''struct Envelope {
 double y[65];
 Envelope(){std::fill_n(y,65,-INFINITY);}
 void include(double hi,double radius){
    for(int k=0;k<=64;k++)y[k]=max(y[k],add(hi,mul(k/128.,radius)));
 }
 double upper(double h,double offset,double v)const{
    if(h<=0 || v>h*.5)return INFINITY;
    int k=std::min(63,int(128*v/h));
    // Both coefficients rounded up, grid points are exact for binary32 h.
    double l=add((k+1)*h,-128*v),r=add(128*v,-k*h);
    if(l<0 || r<0)return INFINITY;
    // Negative grid maxima can safely be raised to zero.
    return add(offset,add(mul(l,max(0.,y[k])),mul(r,max(0.,y[k+1]))));
 }
};
struct Index {''')
replace('std::vector<Block> blocks,parents;', 'std::vector<Block> blocks,parents;std::vector<Envelope> suffix;')
replace('parents((size-K-1)/256+1){','parents((size-K-1)/256+1),suffix(parents.size()){')
replace('b.include(hi,lo,root(norm));','suffix[p/256].include(hi,root(norm));b.include(hi,lo,root(norm));')
replace('  }\n }\n};\ninline int dot','''  }
  for(int j=int(suffix.size())-2;j>=0;j--)
    for(int k=0;k<=64;k++)suffix[j].y[k]=max(suffix[j].y[k],suffix[j+1].y[k]);
 }
};
inline int dot''')
replace('  if(i%256==0 && p->parents','''  if(i%256==0){
   out[7]++;
   if(p->suffix[i/256].upper(h,offset,norm)<top.floor()){
     out[6]=p->n-K-i;break;
   }
  }
  if(i%256==0 && p->parents''')
replace('if(b.upper(h,offset,norm)<top.floor())continue;', 'if(i+4096>=p->n-K && b.upper(h,offset,norm)<top.floor())continue;')
replace('int scanned=0,full=K;', 'int scanned=0,full=K;out[6]=out[7]=out[8]=0;')
replace('out[6]=p->n-K-i;break;', 'out[6]=p->n-K-i;out[8]=int(out[6]>=1000);break;')
Path('xiii.cpp').write_text(src)
