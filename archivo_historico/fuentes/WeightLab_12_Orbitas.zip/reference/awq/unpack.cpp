#include <cstdint>
// AutoAWQ WQLinear_GEMM has eight output channels per packed word.
// The low half holds even channels, the high half odd channels.
extern "C" void unpack(const uint32_t* q, const uint32_t* z, const _Float16* s,
                       int pitch, int rows, int cols, float* dst) {
    for (int i=0; i<rows; ++i) {
        const auto *qw=q+i*pitch/8, *zw=z+(i/128)*pitch/8;
        const auto *scale=s+(i/128)*pitch;
        for (int j=0; j<cols; j+=8) {
            uint32_t w=qw[j/8], zero=zw[j/8];
            #pragma GCC unroll 8
            for (int lane=0; lane<8; ++lane) {
                int shift=(lane/2)*4 + (lane%2)*16;
                int delta=int((w>>shift)&15)-int((zero>>shift)&15);
                dst[i*cols+j+lane]=delta*float(scale[j+lane]);
            }
        }
    }
}
