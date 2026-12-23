#include <stdint.h>
static uint8_t v[10];
void empieza(void){for(int i=0;i<10;i++)v[i]=0;}
int voto(unsigned k){v[k]++;unsigned a=0,b=0;for(int i=0;i<10;i++){if(v[i]>a){b=a;a=v[i];}else if(v[i]>b)b=v[i];}return a-b>=3;}
int gana(void){int g=0;for(int i=1;i<10;i++)if(v[i]>v[g])g=i;return g;}
