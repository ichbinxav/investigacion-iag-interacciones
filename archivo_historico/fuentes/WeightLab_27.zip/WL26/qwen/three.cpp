#include <cmath>
#include <algorithm>
#include <numeric>
#include <cstring>
#include <cstdint>
using namespace std;
constexpr int size25=3056; // 16 selector bytes, 128 scales bytes, 2912 symbol bytes
extern "C" int three(const uint16_t *src,unsigned char*out,float*vals,int count,int dim,const float*probe){
 int changes=0;
 #pragma omp parallel for reduction(+:changes)
 for(int t=0;t<count;t++){
  float cost[64][3],dot[64][3][4]={},w[128],x[64][3][128];_Float16 scales[64][3];int idx[64],b[64];auto p=out+t*size25;
  for(int g=0;g<64;g++){
   int start=t*8192+g*128;float ss=0;
   for(int j=0;j<128;j++){uint32_t u=uint32_t(src[start+j])<<16;memcpy(w+j,&u,4);ss+=w[j]*w[j];}
   for(int d=0;d<3;d++){
    float hi=(1<<(d+1))-.5f;
    float s=max(1e-7f,sqrtf(ss/128)*(d==0?.995f:d==1?.587f:.337f));
    for(int it=0;it<2;it++){
     float inv=1/s,xy=0,xx=0;
     for(int j=0;j<128;j++){
      float q=clamp(floorf(w[j]*inv)+.5f,-hi,hi);
      xy+=q*w[j];xx+=q*q;
     }
     s=max(1e-7f,xy/xx);
    }
    scales[g][d]=s;s=float(scales[g][d]);float inv=1/s,loss=0;
    for(int j=0;j<128;j++){
     float q=clamp(floorf(w[j]*inv)+.5f,-hi,hi);x[g][d][j]=q+hi;
     float err=q*s-w[j];loss+=err*err;
    }
    if(probe)for(int r=0;r<4;r++){
     float sum=0;auto a=probe+r*dim+start%dim;
     for(int j=0;j<128;j++)sum+=a[j]*((x[g][d][j]-hi)*s-w[j]);
     dot[g][d][r]=sum;
    }
    cost[g][d]=loss;
   }
   idx[g]=g;b[g]=1;
  }
  sort(idx,idx+64,[&](int i,int j){return cost[i][0]-cost[i][1]<cost[j][0]-cost[j][1];});
  for(int a=0;a<19;a++)b[idx[a]]=0;
  sort(idx+19,idx+64,[&](int i,int j){return cost[i][1]-cost[i][2]>cost[j][1]-cost[j][2];});
  for(int a=19;a<28;a++)b[idx[a]]=2;
  if(probe)for(int begin=0;begin<64;){
   int end=min(64,begin+(dim-((t*8192+begin*128)%dim))/128);
   float e[4]={};for(int i=begin;i<end;i++)for(int r=0;r<4;r++)e[r]+=dot[i][b[i]][r];
   for(int step=0;step<2;step++){
    float best=0;int a=-1,c=-1;
    for(int i=begin;i<end;i++)for(int j=i+1;j<end;j++){
     int l=b[i],h=b[j];if(l==h)continue;
     float ds=cost[i][h]+cost[j][l]-cost[i][l]-cost[j][h];
     for(int r=0;r<4;r++){
      float k=dot[i][h][r]+dot[j][l][r]-dot[i][l][r]-dot[j][h][r];
      ds+=.04f*k*(2*e[r]+k);
     }
     if(ds<best){best=ds;a=i;c=j;}
    }
    if(a<0)break;
    for(int r=0;r<4;r++)e[r]+=dot[a][b[c]][r]+dot[c][b[a]][r]-dot[a][b[a]][r]-dot[c][b[c]][r];
    swap(b[a],b[c]);changes++;
   }
   begin=end;
  }
  memset(p,0,16);int off=144;
  for(int g=0;g<64;g++){
   int d=b[g],bits=2+d;p[g/4]|=d<<(2*(g%4));memcpy(p+16+g*2,&scales[g][d],2);
   for(int j=0;j<128;j+=8){
    unsigned u=0;for(int a=0;a<8;a++)u|=unsigned(x[g][d][j+a])<<(a*bits);
    for(int a=0;a<bits;a++)p[off++]=u>>(8*a);
   }
  }
 }
 return changes;
}
extern "C" void restore(const unsigned char*src,float*y,int count){
 #pragma omp parallel for
 for(int t=0;t<count;t++){
  auto p=src+t*size25;int off=144;
  for(int g=0;g<64;g++){
   int bits=2+((p[g/4]>>(2*(g%4)))&3),mask=(1<<bits)-1;
   _Float16 scale;memcpy(&scale,p+16+g*2,2);
   for(int j=0;j<128;j+=8){
    unsigned u=0;for(int a=0;a<bits;a++)u|=unsigned(p[off++])<<(8*a);
    for(int a=0;a<8;a++)y[t*8192+g*128+j+a]=(int((u>>(a*bits))&mask)-.5f*mask)*float(scale);
   }
  }
 }
}
