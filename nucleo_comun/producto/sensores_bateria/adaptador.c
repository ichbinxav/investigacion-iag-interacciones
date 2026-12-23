/* Próxima lectura segura. Temperatura en centésimas de °C; tabla redondeada hacia abajo cada 0,25 °C hasta el umbral.
   La tabla la genera el PC a partir de umbral, tau y ambiente máximo. x debe incluir ya el error máximo de la sonda. */
#include <stdint.h>
#define N 33
extern const uint16_t tabla[N];            /* segundos mínimos hasta el umbral desde 0,00; 0,25; ...; 8,00 °C */
uint16_t siguiente(int16_t x, uint16_t D) {
    if (x < 0) x = 0;
    if (x >= 800) return D;
    return tabla[(x + 24) / 25] + D;       /* celda caliente: nunca promete de más */
}
