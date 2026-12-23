// CPU GPTQ. Build: g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared gptq.cpp -o _gptq.so
#include <cmath>
#include <cstdint>
#include <algorithm>
constexpr int G=128;
inline float code(float x,float inv,float z,float lim) {
    return std::min(lim,std::max(0.0f,std::nearbyint(x*inv)+z));
}
extern "C" void gptq_block(float *w, int rows,int cols,const float *r, float *err,
                            uint8_t *codes, _Float16 *scales,uint8_t *zeros,
                            int bits,int clip,int threads){
    const float L=float((1<<bits)-1);
    #pragma omp parallel for num_threads(threads) schedule(static)
    for(int i=0;i<rows;++i){
        float *x=w+i*cols;
        float lo=0.0f,hi=0.0f;
        #pragma omp simd reduction(min:lo) reduction(max:hi)
        for(int p=0;p<G;++p){ lo=std::min(lo,x[p]);hi=std::max(hi,x[p]); }
        float base=std::max((hi-lo)/L, 0x1p-24f);
        float s=base, z=std::nearbyint(-lo/base);
        if(clip){
            float best=INFINITY;
            for(int t=0;t<3;++t){
                float a=base*(1.0f-0.1f*t);
                float y=std::min(L,std::nearbyint(-lo/a));
                float inv=1.0f/a;
                float norm=0,dot=0;
                #pragma omp simd reduction(+:norm,dot)
                for(int p=0;p<G;++p){
                    float q=code(x[p],inv,y,L)-y;
                    norm+=q*q;dot+=x[p]*q;
                }
                if(norm>0.0f) a=std::max(dot/norm,0x1p-24f);
                inv=1.0f/a;
                float loss=0.0f;
                #pragma omp simd reduction(+:loss)
                for(int p=0;p<G;++p){
                    float e=x[p]-a*(code(x[p],inv,y,L)-y);
                    loss+=e*e;
                }
                if(loss<best){best=loss;z=y;s=a;}
            }
        }
        s=std::max(s,0x1p-24f);
        scales[i*(cols/G)]=(_Float16)s;
        zeros[i*(cols/G)]=(uint8_t)z;
        s=float(scales[i*(cols/G)]);
        float inv=1.0f/s;
        for(int j=0;j<G;++j){
            float q=code(x[j],inv,z,L);
            const float *row=r+j*cols;
            float e=(x[j]-(q-z)*s)/row[j];
            codes[i*cols+j]=(uint8_t)q;
            err[i*G+j]=e;
            #pragma omp simd
            for(int k=j+1;k<G;++k)x[k]-=e*row[k];
        }
    }
}
