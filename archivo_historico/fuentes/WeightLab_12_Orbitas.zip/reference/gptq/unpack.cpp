#include <cstdint>
// Qwen GPTQ packs weights along the input axis and zeros along the output axis.
extern "C" void unpack(const uint32_t* q, const uint32_t* z, const _Float16* s,
                       const uint32_t* groups, int pitch, int rows, int cols, float* dst) {
    for (int i=0; i<rows; ++i) {
        const auto *qw=q+(i/8)*pitch, *zw=z+groups[i]*(pitch/8);
        const auto *scale=s+groups[i]*pitch;
        const int shift=(i%8)*4;
        for (int j=0; j<cols; j+=8) {
            uint32_t packed=zw[j/8];
            #pragma GCC unroll 8
            for (int t=0; t<8; ++t) {
                int code=(qw[j+t]>>shift)&15;
                int zero=((packed>>(4*t))&15)+1;
                dst[i*cols+j+t]=(code-zero)*float(scale[j+t]);
            }
        }
    }
}
