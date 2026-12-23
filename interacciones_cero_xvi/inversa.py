from pathlib import Path
s=Path('xvi.cpp').read_text().replace('F=64','F=16')
s=s[:s.index(' for(const auto& item:list)')]+''' std::vector<uint8_t> closed(list.size(),0);
 size_t remaining=list.size();
 auto close=[&](int start){
    while(use && remaining){
        const Entry &e=list[remaining-1];
        out[7]++;
        if(add(offset,mul(h,e.key))>=top.floor())break;
        remaining--;
        if(e.begin>=start){closed[e.begin/F]=1;out[6]+=F;}
    }
 };
 for(int i=0;i<p->n-K;i+=B){
   if(i%2048==0)close(i);
   if(closed[i/F])continue;
   out[8]+=F;
''' +s[s.index('  scanned+=B;'):]
s=s.replace(' }\n save(top,out);out[4]=scanned;', ' save(top,out);out[4]=scanned;')
Path('inversa.cpp').write_text(s)
Path('variante.py').write_text(Path('motor.py').read_text().replace('xvi.so','inversa.so'))
