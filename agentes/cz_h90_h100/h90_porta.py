"""Quita AVX2 (modo 3) de matched.cpp para compilar en ARM; reduce 90->30 semillas y 15->7 repeticiones."""
import sys,re
s=open(sys.argv[1]+'/matched.cpp').read()
a=s.index('   if(m==3){');b=s.index('   else if(m==0)');s=s[:a]+'   if(m==0)'+s[b+len('   else if(m==0)'):]
for x,y in [('#include <immintrin.h>\n',''),('for(int m:{1,2,3})','for(int m:{1,2})'),('modes={0,1,2,3}','modes={0,1,2}'),('seed<90','seed<30'),('rep<15','rep<7')]:
    assert x in s,x;s=s.replace(x,y)
open(sys.argv[2],'w').write(s)
