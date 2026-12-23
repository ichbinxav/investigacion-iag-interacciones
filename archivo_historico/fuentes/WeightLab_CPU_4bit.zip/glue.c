#include <stdlib.h>
#include <string.h>
float ggml_table_f32_f16[65536];
void ggml_abort(const char*f,int i,const char*m,...){abort();}
__attribute__((constructor))static void init(){for(int i=0;i<65536;i++){_Float16 v;memcpy(&v,&i,2);ggml_table_f32_f16[i]=v;}}
