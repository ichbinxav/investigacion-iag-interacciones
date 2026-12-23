from pathlib import Path
src=Path('../interacciones_cero_xiv/xiv.cpp').read_text()
s=src[:src.index('struct Envelope')]+'''
constexpr int F=64,G=32;
struct Entry {double key;int begin;};
''' +src[src.index('struct Index {'):]
s=s.replace('std::vector<Block> blocks,parents;std::vector<Envelope> suffix;','std::vector<Block> blocks;std::vector<Entry> lists[G+1];')
s=s.replace('parents((size-K-1)/256+1),suffix(parents.size())','').replace('blocks((size-K)/B),{','blocks((size-K)/B){')
s=s.replace('   auto &b=blocks', '   if(p%F==0)for(int k=0;k<=G;k++)lists[k].push_back({-INFINITY,p});\n   auto &b=blocks')
s=s[:s.index('   suffix[p/256]')]+'''   double radius=root(norm);
   for(int l=0;l<=G;l++){
     auto &r=lists[l].back();r.key=max(r.key,add(hi,mul(l/128.,radius)));
   }
   b.include(hi,lo,radius);
''' + s[s.index('   float s=float(root'):]
s=s[:s.index('  for(int j=int(suffix')]+'''  for(auto &list:lists)std::sort(list.begin(),list.end(),[](Entry a,Entry b){
     return a.key>b.key || (a.key==b.key && a.begin<b.begin);
  });
''' + s[s.index(' }\n};\ninline int dot'):]
s=s[:s.index(' double a1=root')]+''' int cell=0;
 bool use=h>0 && norm<=.25*h;
 if(use){
    cell=std::min(G,int(norm*128/h)+1);
    // Compare using exact multiples of the binary32 pivot.
    if(cell*h<norm*128)use=false;
 }
 out[9]=use?cell:-1;
 const auto &list=p->lists[cell];
 for(const auto& item:list){
   out[7]++;
   if(use && add(offset,mul(h,item.key))<top.floor()){
      out[6]=p->n-K-out[8];break;
   }
   int end=std::min(p->n-K,item.begin+F);
   out[8]+=end-item.begin;
   for(int i=item.begin;i<end;i+=B){
    if(p->blocks[i/B].upper(h,offset,norm)<top.floor())continue;
''' + s[s.index('  scanned+=B;'):]
s=s.replace(' save(top,out);out[4]=scanned;', ' }\n save(top,out);out[4]=scanned;')
s=s.replace('double sub[2]={},','double ')
s='\n'.join(l for l in s.splitlines() if 'sub[j/256]' not in l)
Path('xvi.cpp').write_text(s+'\n')
