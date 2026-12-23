from pathlib import Path
s=Path('../interacciones_cero_xiii/xiii.cpp').read_text()
s=s[:s.index('struct Envelope')]+'''struct Envelope {
 float y[9][9]={};
 void include(double hi,double a,double b){
   for(int j=0;j<=8;j++)for(int k=0;k<=8;k++){
     double val=add(hi,add(mul(a,j/32.),mul(b,k/32.)));
     if(val>y[j][k]){
       if(val>std::numeric_limits<float>::max())y[j][k]=INFINITY;
       else {float v=float(val); y[j][k]=v<val?std::nextafter(v,INFINITY):v;}
     }
   }
 }
 double upper(double h,double offset,double a,double b)const{
   if(h<=0 || a>h*.25 || b>h*.25)return INFINITY;
   int j=std::min(7,int(32*a/h)),k=std::min(7,int(32*b/h));
   double x0=add((j+1)*h,-32*a),x1=add(32*a,-j*h);
   double y0=add((k+1)*h,-32*b),y1=add(32*b,-k*h);
   if(std::min({x0,x1,y0,y1})<0 || !std::isfinite(y[j+1][k+1]))return INFINITY;
   auto f=[&](int i){return add(mul(y0,y[i][k]),mul(y1,y[i][k+1]));};
   double top=add(mul(x0,f(j)),mul(x1,f(j+1)));
   auto d=_mm_div_round_sd(_mm_set_sd(top),_mm_set_sd(h),RU);
   return add(offset,_mm_cvtsd_f64(d));
 }
};
'''+s[s.index('struct Index'):]
s=s.replace('double norm=0,L[N]','double sub[2]={},norm=0,L[N]').replace('    norm=add(norm,max(sq(L[j])','    sub[j/256]=add(sub[j/256],max(sq(L[j]),sq(H[j])));\n    norm=add(norm,max(sq(L[j])').replace('suffix[p/256].include(hi,root(norm))','suffix[p/256].include(hi,root(sub[0]),root(sub[1]))')
s=s.replace('for(int k=0;k<=64;k++)suffix[j].y[k]=max(suffix[j].y[k],suffix[j+1].y[k]);','for(int k=0;k<9;k++)for(int l=0;l<9;l++)suffix[j].y[k][l]=max(suffix[j].y[k][l],suffix[j+1].y[k][l]);')
s=s.replace('double L[N],H[N],norm=0','double sub[2]={},L[N],H[N],norm=0').replace('  norm=add(norm,max(sq(l)','  sub[j/256]=add(sub[j/256],max(sq(l),sq(r)));\n  norm=add(norm,max(sq(l)')
s=s[:s.index(' for(int i=0;i<p->n-K;i+=B)')]+''' double a1=root(sub[0]),a2=root(sub[1]);
 int limit=p->n-K;
 auto search=[&](int start){
    int l=start/256,r=(limit+255)/256;
    while(l<r){
      int mid=(l+r)/2;
      out[7]++;
      if(p->suffix[mid].upper(h,offset,a1,a2)<top.floor())r=mid;
      else l=mid+1;
    }
    limit=std::min(limit,256*l);
    out[6]=p->n-K-limit;out[8]=int(out[6]>=1000);
 };
 search(0);out[9]=out[6];
 for(int i=0;i<limit;i+=B){
  if(i==2048 || i==16384 || i==45056){search(i);if(i>=limit)break;}
''' +s[s.index('  if(i%256==0 && p->parents'):]
Path('xiv.cpp').write_text(s)
