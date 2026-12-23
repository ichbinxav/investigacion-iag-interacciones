# Revisión de las seis partes del patrimonio (23-12-2026)

## Veredicto

La relación cubre las 537 filas y sus cifras son fieles a la matriz. Se puede usar **solo con las correcciones de abajo**.

- La brecha más repetida («original no localizado») es falsa.
- Cuatro estados están rebajados sin motivo.
- Hay cinco aplicaciones «directa» que no lo son, o solo con condiciones añadidas.
- Varias ventajas mezclan efectos o se comparan con un rival débil.
- **Ninguna fila revisada demuestra una ventaja propia frente a la mejor alternativa en una carga real.**

No he modificado los CSV. «Resumen» indica que el fallo está en la lista de resultados útiles que entregó cada parte, no en el CSV.

## 1. Cobertura: pasa

| Parte | Filas | Número |
|---|---|---:|
| 1 | 1–90 | 90 |
| 2 | 91–180 | 90 |
| 3 | 181–270 | 90 |
| 4 | 271–360 | 90 |
| 5 | 361–450 | 90 |
| 6 | 451–537 | 87 |
| **Total** | **1–537** | **537** |

Sin huecos, repetidos ni celdas vacías; 11 columnas en todas. La versión coincide con `MATRIZ_INTERACCIONES.csv` en las 537. En los enunciados no aparece ninguna cifra ajena a la matriz, salvo cambios de escritura.

## 2. Los originales sí están

Las 666 citas a `fuentes_texto/`, `originales/` y `LXVII_recuperado/` que reconoció mi programa llevan a archivos presentes en `OneDrive_1_22-12-2026.zip`, en Descargas. No falta ninguno. Hay que quitar «prueba original no localizada», «prueba no disponible aquí» y «reescribir la prueba», sobre todo en las partes 2 y 3.

## 3. Estados que cambian

| Fila | Dice | Debe decir | Motivo |
|---|---|---|---|
| 115 | reproducido | demostrado, prueba disponible | LII_Teoria §2–4 prueba la cota Beta y la parada |
| 127 | reproducido | demostrado, prueba disponible | IX, teorema 2 |
| 149 | enumerado con n=5 | demostrado para todo n | XXX da la prueba general de tres vías |
| 164 | enumerado con n=4 | demostrado para todo n | XXXII §4 da la prueba general de cinco vías |
| 247, 252 | prueba no disponible | demostrado, prueba leída | LX: teoría y base LIX |
| 244 | prueba no disponible | demostrado, prueba leída | LEEME de LVII |
| 246, 223 | prueba no disponible | prueba disponible, sin releer a fondo | Está en el ZIP |

En 115, 127, 149 y 164 sube el teorema, no el ahorro: los porcentajes siguen siendo simulados o afirmados.

**Estados subidos.** No he encontrado ningún teorema falso marcado «demostrado». Sí hay un riesgo de lectura: en 404, 411, 465, 478 y 521 «demostrado» cubre la corrección o la cota, nunca el porcentaje medido al lado. La 521 es solo una cota superior.

## 4. «Directa» que no lo es

| Fila | Corrección | Qué falta |
|---|---|---|
| 309 | Directa en Sensing. **Extensión** en Etiquetado. **Inaplicable** en Memoria digital, salvo que ya exista un resumen por grupo | Un máximo cierto de respuestas falsas y que preguntar por un grupo cueste como una pregunta. En memoria, un OR obliga a leer el bloque; la parte 3 ya lo dice |
| 338 | **Extensión** en Compute. Directa en Contexto y Routing solo con sus hipótesis | Señal T conocida antes de pagar y casos intercambiables; un fallo de cálculo no lo es por defecto. No cubre un núcleo que elige entre varias políticas |
| 295 | **Extensión** con etiquetas humanas | Función determinista, campos binarios y máximo de errores conocido |
| 375 | Directa en índices y compilación. **Extensión** en caché comercial de prompts | Caducidad, desalojo y límite de espacio |
| 69, 77 | Resumen: en Routing solo es directa la cuenta del techo, con todas las opciones ya evaluadas | El CSV ya lo dice bien |

**Condiciones que deben ir junto a «directa»:**
- **478, 519, 521, 533 en Compute.** Hace falta un tope f real de rondas falsas. En ningún equipo está justificado. Una avería persistente rompe el modelo.
- **282 en Routing.** No se conocen ni las discrepancias entre modelos ni el número de fuentes averiadas.

**Sensores a tokens o pesos.** El resto está bien frenado: 247 es inaplicable a pesos, 115 es extensión en Compute y WeightLab, y 478 es inaplicable a modelos y personas.

## 5. Errores e hipótesis omitidas

**Errores del CSV**
- **533.** Dice «f fallos **por ronda**». Es falso: f cuenta las rondas falsas **de todo el proceso**. Además, la generalización de 4 a B no está pendiente: la suficiencia del reparto cíclico está en XXIX §1 (fila 309). Con la fila 478 da max(f+1, ⌈k(f+1)/B⌉)+f si se permite cualquier grupo de hasta B canales.
- **162.** No se condiciona «al indicador», sino al **recuento global ya medido**, t = min(c, 128−c). Las cifras 16.333, 17.644 y 18.136 cuentan consultas al mismo precio, aunque una devuelva varios bits.
- **337.** El óptimo es de un objetivo auxiliar, P(S)−λc(S); no maximiza evidencia ni respeta un tope fijo de tokens. Tampoco falta toda la comparación: LXIV ya la hizo y pierde. En HotpotQA conserva 1.199 con −18,0 % de tokens, frente a 1.202 con −55,6 %. En 2Wiki, 1.997 con −46,0 % frente a 1.991 con −50,4 %. Es directa como algoritmo y **negativa como ventaja**.
- **8.** El −28,3 % suma parar y elegir el orden. Con la misma parada, el píxel más solicitado usa 37,86 y el método propio 36,16: la mejora propia es del **4,5 %**. No trasladar el 28 % a votos humanos; la regla de parar sí es directa.
- **92.** El rival es débil: BM25 y TF-IDF no están entrenados. El control entrenado por documento empata (parte 1). No es ventaja propia.
- **128.** «Frente a 706.242» compara con el peor rival. El índice de máximos usa menos lecturas (854 frente a 964 a 8 kW y bloques de 5 minutos).
- **129.** «Bloques muy pequeños» es demasiado amplio: suma y cuadrados solo ganan con 5 minutos **y** 7 kW (2.810 frente a 3.328). El 634 del resumen es un mínimo a posteriori, no una lectura utilizable.
- **159.** El suelo log2 C(N,K) vale en media con posiciones uniformes, o como garantía de peor caso. Datos con estructura bajan de él: 59.975 consultas reales frente a 154.658. No sirve para descartar a un cliente con estructura.

**Hipótesis que faltan**
- **338.** Hacen falta respuestas etiquetadas para medir B y un respaldo reproducible. Los 999 casos dan riesgo **medio** ≤0,1 %; los 2.995 dan una cota con 95 % de confianza. Son garantías distintas: no es un ahorro de muestra.
- **164.** Falta el contraste global con **sumas firmadas exactas**, no con bits.
- **282.** También cuentan las referencias con g_a ≤ 2ε, y los pares x=y exigen 2t+1 referencias. Los canales se eligen de antemano.
- **295.** «Parejas discordantes» son observaciones que difieren **solo** en ese campo.
- **242, 235.** El certificado solo cubre omisiones fuera de la lista; confirmar cada candidato cuesta aparte. El riesgo es por mapa, no «entre los aceptados».
- **250.** No vale «cualquier heurística» sin más: el candidato se congela antes del sorteo y sus valores no nulos deben tener módulo ≥80. Certifica posiciones, no amplitudes.
- **244, 247, 252.** La señal se fija antes del sorteo y no se acota el tiempo de búsqueda. Con 10 cambios o más, la regla de 252 gasta siempre 100 sumas; la media de 85,33 es simulada y no se compara con la cota.
- **262.** Conserva el ganador, no el reparto de votos. Exige ventaja estricta o desempate fijado.
- **342.** Supone una única respuesta correcta. Un modelo aleatorio no la cumple tal cual.
- **60.** El 56,2 % supone que el recorte pierde toda la caché. Si conserva parte, el umbral cambia (74,5 % con la mitad).
- **71, 59, 80.** El 37–52 % es coste de **entrada**, sin respuestas generadas. El 1,9 % y el 5 % son ahorros; la 80 está solo afirmada.
- **196–207.** La variante de maíz se eligió tras ver los datos. 13 de 240 espectros quedan fuera de las cotas, sin garantía. No se cobra el entrenamiento.
- **320, 328.** f cuenta juntos los fallos de la referencia y de la lectura nueva.

**Precisiones del resumen**
- **217, 218.** Sí hay teorema para k=1: XXVIII (fila 305) cubre OR y AND para todo n y todo ancho. `ventanas/DEMOSTRACION.md` cubre 1<k<w.
- **331, 335.** El argumento para entradas en [−1,1] ya estaba en Base_redondeo; no es del auditor. La fórmula no es novedad (Reznik).
- **181–186.** «12,4 veces el margen» es el percentil 99 del error (3.708,9 W frente a 300 W), no el error típico.
- **113.** «Todas las líneas» contradice al CSV, que excluye tres. Los costes son supuestos.
- **12.** El margen en Diabetes es de un 3 % (0,128 frente a 0,132 ms). La victoria es clara en 2 de 5 matrices, no en 3.

**465: correcta.** Sospeché que solo certificaba si los grupos seguían siendo ciertos. La prueba de h110 lo desmiente: si cada recuento de una fila es cero o el total, y el total llena el grupo, la fila queda certificada sin suponer nada más. No cubre el ahorro medido ni la reparación si falla.

## 6. Negativos que deben seguir visibles

- **485:** mantener todos los mundos compatibles gana a la cancelación, que gasta un 29,23 % más. Debe acompañar siempre a la 478.
- **337 con 63 y 66:** el cierre óptimo pierde ante controles simples.
- **129, 136, 151, 183, 196, 218, 251, 335, 467 y 469** están conservados.
- **478, contraejemplos** (`agentes/demostraciones/INFORME.md`): la equivalencia de la estrella falla con costes distintos y con grupos; los canales duplicados hay que fundirlos; las averías persistentes rompen la fórmula de rondas.
- **478, originalidad** (`agentes/antecedentes_teoremas/INFORME.md`): la cota inferior se deduce de un lema de 2011 y el caso de un canal es de 1992. Solo la cota superior con grupos solapados sigue sin antecedente encontrado, lo que no prueba que sea nueva.

## 7. Qué he comprobado y con qué

- **Con el original:** filas 98, 107, 164, 166, 301 y 316, además de las pruebas de 115, 127, 149, 244, 247, 252, 305, 309 y 465. Leí también las partes matemáticas de V, XXII, XLVII, LVI, LXI, LXII, LXIV y LXVI.
- **Solo contra la matriz**, sin discrepancia de cifras: 20, 33, 104, 125, 133, 145, 155, 169, 188, 205, 221, 226, 258, 277, 289, 326, 345, 353, 367, 385, 409, 428, 445, 455, 467, 488, 501, 509, 524 y 537. También 3, 4, 16, 17, 24, 29, 41, 73, 364, 398, 473, 484, 522 y 536.
- **Con registros:** el 45,9 % de CIFAR-10H (fila 262) está en `votos_cifar10h/post_unoauno.log`: 278.424 votos y 100 % de decisiones conservadas.
- **Cuentas rehechas a mano:** 56,2 % y 74,5 % (fila 60), 19.002 y 8.600 (136), 3,5 % (159) y 9,9 % (162), entre otras.

**Límites.** La mayoría de las 30 filas repartidas se contrastó solo con la matriz: si la matriz se equivoca, no lo habría visto. No recalculé las cotas de LVII, LIX y LX, no repetí mediciones y no revisé la fila 270 a fondo. Leer una prueba sin hallar fallo no es una revisión externa.

Aparte de este archivo, dejé unos programas de lectura en la carpeta temporal de la sesión, fuera de `patrimonio`. No descargué, borré ni extraje nada.

## 8. Qué hacer primero

1. Corregir 533, 309, 338, 337 y 162: son las que cambian una decisión.
2. Quitar la brecha de «originales no localizados» y subir 115, 127, 149 y 164.
3. Para demostrar ventaja, medir contra el rival fuerte: control entrenado por documento en Contexto, índice de máximos en Memoria, y huella o suma de comprobación en Compute.
