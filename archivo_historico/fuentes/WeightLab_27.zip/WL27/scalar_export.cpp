#include <cstdint>
#include <cstring>
#include <algorithm>
#include <cmath>

extern "C" void round_weighted(float* weights, const float* importance, int groups, int width, int bits, uint16_t* scales) {
    constexpr int group_size = 128;
    const float upper = (float((1 << bits) - 1)) * 0.5f;
    const float multipliers[] = {1.5f, 2.2f, 3.0f, 4.0f, 6.0f};
    #pragma omp parallel for schedule(static)
    for (int group = 0; group < groups; ++group) {
        float* row = weights + group * group_size;
        const float* gain = importance + (group * group_size) % width;
        float square = 0, mass = 0, max_value = 0;
        for (int i = 0; i < group_size; ++i) {
            square += gain[i] * row[i] * row[i];
            max_value = std::max(max_value, std::abs(row[i]));
            mass += gain[i];
        }
        const float rms = std::sqrt(square / std::max(1e-8f, mass));
        float best_scale = 1.f;
        float best_error = INFINITY;
        for (int trial = 0; trial < 6; ++trial) {
            const float guess = trial == 5 ? max_value : rms * multipliers[trial];
            float scale = std::max(guess / upper, 6e-8f);
            for (int iter = 0; iter < 3; ++iter) {
                const float inverse = 1.f / scale;
                float cross = 0, norm = 0;
                for (int i = 0; i < group_size; ++i) {
                    const float q = std::clamp(std::floor(row[i]*inverse)+0.5f,-upper,upper);
                    cross += gain[i]*row[i]*q;
                    norm += gain[i]*q*q;
                }
                scale = std::max(cross/std::max(norm,1e-12f),6e-8f);
            }
            scale = std::max(float((_Float16)scale),6e-8f);
            const float inverse = 1.f / scale;
            float error = 0;
            for (int i = 0; i < group_size; ++i) {
                const float q = std::clamp(std::floor(row[i]*inverse)+0.5f,-upper,upper);
                const float d = q*scale-row[i];
                error += gain[i]*d*d;
            }
            if (error < best_error) {
                best_error = error;
                best_scale = scale;
            }
        }
        const _Float16 stored_scale = (_Float16)best_scale;
        if (scales) std::memcpy(scales + group, &stored_scale, sizeof(stored_scale));
        const float inverse = 1.f / best_scale;
        for (int i = 0; i < group_size; ++i) {
            row[i] = std::clamp(std::floor(row[i]*inverse)+0.5f,-upper,upper)*best_scale;
        }
    }
}
