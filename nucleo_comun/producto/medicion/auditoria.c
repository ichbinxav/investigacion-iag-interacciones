#include <stdint.h>
static int32_t w[4];static uint8_t alarma;
static const int16_t P[]={-27,-58,-131,-309,454,609,774,912};
int audita(int fallo){for(int i=0;i<4;i++){if(w[i]>-2000000000)w[i]+=P[fallo?i+4:i];if(w[i]>=1122)alarma=1;}return alarma;}
