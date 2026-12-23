# Enmienda: 64 estados con compensación

22 de diciembre de 2026, escrita con las pérdidas del examen sin abrir. En ese momento solo existía, sellada, la de `wiki/compn4`.

**Brazo nuevo, `comps`:** rejilla de 64 estados con tabla aprendida en una fuente gaussiana, compensación de error arrastrada por cada camino y sin escala por columna. Mismos bytes que `compn` a los mismos bits. La tabla es universal: entre 1 y 4 KB por archivo, no contados. Se eligió por el error ponderado en activaciones reservadas de tres matrices (entre un 15 y un 21 % menos que `compn`), sin mirar ninguna perplejidad.

Brazos: comps3 y comps4 con `wiki` y `tres`; comps2 y compn2 con `wiki`.

**Criterios añadidos**, mismos textos, estadística y regla que en `PROTOCOLO.md`, todos con calibración `wiki`:
- **E1.** comps3 frente a compn3 y comps4 frente a compn4. Deben cumplir los dos.
- **E2.** comps3 frente al GPTQ propio de 4 bits, calibrado igual, con un 24 % menos de bytes internos.
- **E3.** comps3 frente a gptq_of y awq_of. Deben cumplir los dos.

Los criterios 1 a 3 no cambian. El GPTQ propio es simétrico y sin orden de activación; uno más fuerte podría cambiar E2. La combinación sigue la idea de QTIP y no se presenta como método nuevo.
