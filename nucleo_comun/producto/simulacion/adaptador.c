/* Cuándo volver a medir. x: valor eficaz; q = nivel/alarma con el error de lectura ya sumado, en 1/256. Horas en 1/16.
   La tabla lleva ln(256/q)/g redondeado hacia abajo: la rellena el ajuste. */
#include <stdint.h>
extern const uint16_t espera[16];              /* q en tramos de 16; se usa el borde alto del tramo */
uint16_t siguiente(uint32_t q, uint16_t D, uint16_t tope) {
    uint32_t t = D;
    if (q < 256) t += espera[q >> 4];
    return t < tope ? t : tope;
}
