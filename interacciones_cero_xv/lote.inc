template<int T>
int run(const Index*p,const float*x,int*out){
 State st[T]{};
 int full=K*T,read=0,logical=0,families=0,initial=0;
 for(int k=0;k<T;k++){
  if(!st[k].init(p,x+k*N))return -2;
  initial+=p->n-K-st[k].limit;
 }
 for(int i=0;i<p->n-K;i+=256){
  bool active[T];int nactive=0;
  for(int k=0;k<T;k++){
    State &q=st[k];
    if(i==2048||i==16384||i==45056)q.cut(p,i);
    active[k]=i<q.limit && p->parents[i/256].upper(q.h,q.offset,q.norm)>=q.top.floor();
    nactive+=active[k];
  }
  if(!nactive)continue;
  families++;
  int end=std::min(i+256,p->n-K);read+=end-i;logical+=(end-i)*nactive;
  for(int j=i;j<end;j+=8){
    const auto &r=p->metas[j/8];
    alignas(32) int scores[T][8];
    for(int lane=0;lane<8;lane++){
      __m512i acc[T]={};
      auto code=p->codes[j+lane].c;
      for(int d=0;d<N;d+=64){
       auto row=_mm512_load_si512(code+d);
       #pragma GCC unroll 8
       for(int k=0;k<T;k++)acc[k]=_mm512_dpbusd_epi32(acc[k],_mm512_load_si512(st[k].bytes+d),row);
      }
      for(int k=0;k<T;k++)scores[k][lane]=_mm512_reduce_add_epi32(acc[k])-r.adjust[lane];
    }
    for(int k=0;k<T;k++)if(active[k]){
      auto &q=st[k];
      auto z=_mm512_cvtepi32_pd(_mm256_load_si256((__m256i*)scores[k]));
      auto f=[](const double*a,double b){return _mm512_mul_round_pd(_mm512_loadu_pd(a),_mm512_set1_pd(b),RU);};
      auto up=_mm512_add_round_pd(_mm512_set1_pd(q.offset),f(q.h<0?r.lo:r.hi,q.h),RU);
      auto v=_mm512_mul_round_pd(z,_mm512_set1_pd(q.step),RU);
      up=_mm512_add_round_pd(up,_mm512_mul_round_pd(v,_mm512_loadu_pd(r.scale),RU),RU);
      up=_mm512_add_round_pd(up,f(r.err,q.norm),RU);
      up=_mm512_add_round_pd(up,f(r.qnorm,q.err),RU);
      unsigned mask=_mm512_cmp_pd_mask(up,_mm512_set1_pd(q.top.floor()),_CMP_GE_OQ);
      while(mask){
        int l=__builtin_ctz(mask);mask&=mask-1;
        int id=r.id[l];q.top.add(id,p->W+size_t(id)*N,x+k*N);full++;
      }
    }
  }
 }
 for(int k=0;k<T;k++)save(st[k].top,out+4*k);
 out[32]=full;out[33]=read;out[34]=logical;out[35]=families;out[36]=initial;
 return 0;
}
extern "C" int rank15(const Index*p,const float*x,int*out,int n){
 if(!xi::Top::environment_ok())return -1;
 if(n==8)return run<8>(p,x,out);
 if(n==1)return run<1>(p,x,out);
 if(n==7)return run<7>(p,x,out);
 return -3;
}
