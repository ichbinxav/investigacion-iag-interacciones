# ¿Cuantización de vectores mejor que el códec actual, a 2–3 bits y mismos bytes? Protocolo del modelo entero

Escrito el 22-12-2026 después de la fase 1 (seis matrices, 2 y 3 bits, completa) y **antes** de abrir el examen. Solo se había mirado la perplejidad de 16 ventanas de `cal` (4000–4015) para comprobar que el programa funciona: original 23,48; codec 98,10 y rej64 77,25 a 2 bits; codec 29,98 a 3 bits.

**Modelo:** Qwen2.5-0.5B-Instruct. Solo se comprimen las 168 matrices de los 24 bloques. Vocabulario, normas y sesgos quedan en BF16 en todos los brazos.
**Examen:** `dev`, ventanas 152 a 663 (512 ventanas de 256 tokens), abiertas una sola vez por brazo, al final. Cálculo en CPU, float32 dentro de cada capa y BF16 entre capas, igual para todos.
**Calibración:** diagonal de activaciones de 96 ventanas de `cal`. Las tablas de las rejillas se aprendieron con ruido gaussiano sintético, no con el modelo.

## Brazos, a 2 y a 3 bits (aqlm, solo a 2)
| Brazo | Qué es |
|---|---|
| original | pesos sin comprimir |
| codec | códec actual (4 estados, tabla fija) + igualación por columnas del proyecto |
| rej64 | mismo contenedor y mismos bytes; 64 estados, tabla aprendida de 2^(6+b) valores, final circular |
| aqlm | b diccionarios de 256×8 por matriz, peso diagonal, escala por fila; k_proj y v_proj comparten diccionarios entre las 24 capas. Versión corta: 10 iteraciones, haz 8 |
| rej256 | como rej64 con 256 estados (secundario) |
| mixto | aqlm en q_proj y o_proj, rej256 en el resto (exploratorio, regla elegida mirando la fase 1) |

**AQLM a 3 bits no pasa** la puerta de la fase 1: la media geométrica baja, pero empeora en gate_proj 0 (+10 %) y up_proj 23 (+7 %). E8P no pasa: en la fase 1 quedó peor que el códec actual. Ningún brazo compensa el error entre columnas.
No se cuentan las cabeceras por tesela del archivo del proyecto (iguales en todos los brazos) ni las tablas universales de las rejillas (512 B a 4 KB por archivo, una sola vez).
**Presupuesto por matriz:** 16b+2 bytes por 128 pesos + 2 bytes por columna. El programa se detiene si AQLM lo pasa.

## Criterio de éxito
- Principales: rej64 frente a codec a 2 y a 3 bits, y aqlm frente a codec a 2 bits (tres contrastes).
- **Respaldado** si la perplejidad baja y el intervalo del 95 % (ventanas emparejadas, 20.000 réplicas, semilla 7) excluye el cero. **Útil** si además baja al menos un 5 %.
- Lo demás es descriptivo. Sin corrección por comparaciones múltiples; se dirá.
- Si por tiempo no se ejecuta algún brazo, se dirá. Se conservan los resultados desfavorables.
