# Auditoría 25: demostración de ventanas y sus programas exactos

## Veredicto
**La demostración aguanta.** He seguido los Pasos 1 a 7 y los Lemas 1 a 4 uno a uno y no encuentro ningún hueco. Los programas dan lo que dicen. Los fallos están en cómo se cuenta: falta decir que leerlo todo queda casi igual de bien con esta medida, y dos comprobaciones no se pueden repetir tal como están.

## Fallos

**Grave:** ninguno en la prueba.

**Medios**
1. **El documento principal no avisa de que su medida apenas distingue.** El método óptimo casi empata con leerlo todo. Con una ventana empatan; con n < 2w se llevan como mucho 2 lecturas; con n grande, solo un factor (w+1)/w. Ejemplo: w = 17, k = 9, n = 128 da 57 frente a 64. `ventanas_ruido` ya lo decía para n múltiplo de w, pero no pasó a `ventanas/DEMOSTRACION.md` ni a `OBJETIVOS.md` (línea 46).
2. **«Sin saber nada de la prueba» dice de más.** `ventanas/exactos/sweep.cpp` calcula el certificado con el voraz del Paso 1 (función `Cfull`). Para n = 15 a 17 no había comprobación aparte; hasta 14 sí, en `revision_ventanas/juego.cpp`.

**Leves**
3. Las «1,8 millones de partidas con cadenas de hasta 63» no se pueden repetir: no encuentro ese programa en la carpeta.
4. Las tablas de n ≤ 15 (`s15.txt`, `sweep3_12.txt`, `sweep13_14.txt`) tienen otro formato que el que escribe `sweep.cpp`. No consta qué programa las hizo.
5. `revision_ventanas/largas.cpp` para por tiempo: con la misma semilla dio 1.576.400 y 1.672.400 cadenas. Los 19,8 millones no salen dos veces iguales.
6. `REVISION.md` se quedó atrás: dice que la fórmula falla en los bordes (26 de 90, lo confirmo), pero no da la correcta. Ya existe en `ventanas_bordes/INFORME.md`, y `bordes.cpp` la comprueba: 0 fallos en los mismos 90 casos.

## Mejoras

| Qué | Antes | Después |
|---|---|---|
| Certificado voraz contra otro método, todas las cadenas ([certificado.cpp](certificado.cpp)) | n ≤ 14 | n ≤ 17: 13,7 millones de cadenas más, 0 diferencias |
| Peor exceso de leerlo todo | probado solo si n es múltiplo de w | probado para todo n ≥ w: cd + min(d, ρ), con n = cw + ρ; 0 fallos en 372 casos |
| Adversario contra todos los órdenes de lectura ([pasos.cpp](pasos.cpp)) | n ≤ 14, solo el total | n ≤ 16, también cada bloque y el tramo difícil: 308 casos, 0 fallos |
| «Al alargar, G no baja» (Paso 4) y tope del primer tramo (Paso 3) | sin programa propio para el Paso 4 | 6,5 millones de cadenas, 0 fallos |
| ¿Detectan errores los controles? | no se había probado | 5 adversarios estropeados a propósito: detectados los 5. Un voraz estropeado: detectado |
| Tablas de n ≤ 15 | programa desconocido | 455 casos rehechos con `sweep.cpp`: iguales ([tabla](tablas_n3_15_recalculadas.txt)) |
| Búsqueda en cadenas largas ([largas_repetible.cpp](largas_repetible.cpp)) | cambia en cada pasada | dos pasadas idénticas: 2,4 millones de cadenas, 0 superan la fórmula |

El texto con todo esto está en [DEMOSTRACION_corregida.md](DEMOSTRACION_corregida.md). El original no se ha tocado.

**Para repetir** (compilar con `clang++ -O2 -std=c++17`): `certificado n 3 n`, `pasos 3 14 0`, `pasos 15 16 0`, `pasos 3 12 M` con M de 1 a 5, `largas_repetible 6000 1`.

## Para la IAG (PHI CORE)
- **Ayuda el método, no la fórmula.** Sirven el adversario (Lema 3) para saber cuántas preguntas son inevitables, y estropear un control a propósito para ver si salta.
- **Regla que conviene copiar:** antes de celebrar un «óptimo», medir al rival tonto con la misma vara. Aquí el rival tonto casi empata.
- **No ayuda:** la fórmula no enseña a descubrir leyes ni promete ahorro en datos reales.

## Lo que falta
- Que la lea un matemático de fuera. No hay verificador formal instalado (busqué Lean, Coq y Z3).
- Los casos de n = 16 y 17 del mejor algoritmo no los he recalculado: he comprobado que las tablas guardadas están completas (680 de 680) y su certificado.
- No he repetido la búsqueda de antecedentes ni abierto los artículos.
- `ventanas_azar`, `_certificado`, `_arbitro` y `_ruido` no los he auditado; solo he leído partes. La prueba de los bordes la he leído sin revisarla paso a paso.
- Una tanda se pasó del límite de 40 segundos (unos 2 minutos) y coincidió un rato con otra mía.
