# Máquinas de estados: el método compacto contra los métodos estándar (23-12-2026)

## Conclusión
**El método compacto pierde.** En 1.000 autómatas nuevos gasta 361.903 consultas y el mejor estándar (aprendizaje TTT + prueba Wp) gasta 331.931. El compacto necesita un **9,0 % más** (intervalo del 95 %: 5,9 a 12,2 %). Los dos aciertan los 1.000.

El salto de 252.271 a 83.712 es creíble: con autómatas parecidos obtengo una bajada similar. Pero se debe a haber llegado a una técnica conocida. **La lista de pruebas del certificado compacto es la del método HSI**: coincide palabra por palabra en 200 de 200 modelos.

## Resultado principal
Cota de 7 estados, 5 semillas nuevas, 200 autómatas por semilla, mismo contador para todos. «Cociente» es compacto dividido por el otro método: más de 1 significa que el compacto gasta más.

| Método | Consultas | Símbolos de entrada | Símbolos de salida | Cociente de consultas (95 %) |
|---|---:|---:|---:|---:|
| **TTT + Wp ajustado (rival fijado antes)** | **331.931** | 2.563.205 | 34.959.048 | **1,090 (1,059–1,123)** |
| TTT + Wp sin ajustar | 332.964 | 2.571.018 | 34.990.172 | 1,087 (1,056–1,119) |
| TTT + HSI | 342.818 | 2.657.576 | 35.115.462 | 1,056 (1,024–1,089) |
| L* + Wp | 351.612 | 2.660.824 | 35.127.988 | 1,029 (1,000–1,058) |
| L* + HSI | 360.937 | 2.741.953 | 35.247.399 | 1,003 (0,974–1,032) |
| **Compacto del proyecto** | **361.903** | 2.806.014 | 33.851.253 | 1 |
| TTT + W | 367.014 | 2.860.513 | 35.404.126 | 0,986 (0,953–1,020) |
| L* + W | 383.479 | 2.933.462 | 35.521.708 | 0,944 (0,913–0,974) |
| Anterior del proyecto | 1.298.121 | 9.491.416 | 169.759.779 | 0,279 (0,267–0,292) |

Los estándar de la tabla prueban en orden al azar. Extra, fuera del encargo: TTT + método H, 329.632 consultas.

- Frente al rival, el compacto gasta menos en 160 autómatas, igual en 25 y más en 815.
- Pierde en las cinco semillas y en las cinco familias (del 6 % al 17 % más).
- A favor del compacto: 3 % menos de símbolos de salida que el rival, aunque el intervalo incluye la igualdad (0,930–1,008), y menos cálculo (40 s frente a 73 s).
- También gana con claridad a L* + W y a su versión anterior.

## De dónde sale la diferencia
- **Orden de las pruebas.** El compacto pregunta en orden alfabético. Con orden al azar baja a 350.607, un 3 % menos. Aun así gasta un 5,6 % más que el rival.
- **Lo demás** es usar TTT para aprender y Wp en la última capa de pruebas.
- El compacto queda casi igual que L* + HSI (0,3 % de diferencia), que es lo que hace en esencia.

## Otras cotas y otra forma de contar (secundario)
| Cota | Autómatas | Compacto | TTT + Wp ajustado | Cociente |
|---:|---:|---:|---:|---:|
| 5 | 128 | 10.697 | 8.061 | 1,33 |
| 6 | 172 | 25.138 | 21.550 | 1,17 |
| 8 | 30 | 21.878 | 20.343 | 1,08 |

Sin compartir prefijos (lote de desarrollo): compacto 77.803 y TTT + HSI 69.931.

## Qué es reproducción y qué es reconstrucción
| Parte | Situación |
|---|---|
| `engine`, `inquire`, `compact`, `compact_check` | **Reproducción**: copia literal del apéndice, sin cambios (`original/`) |
| Tabla del emisor (G3) | Escrita a partir de su descripción; no se repitió su aprendizaje de 1.134 consultas, que no se cobra al compacto |
| `finite_audit.py` (cuatro funciones) | **Reconstrucción**; pasa los 16 controles de `compact_check.py` |
| `worlds.py`, `isolated.py` (los autómatas) | **Reconstrucción**: faltan. Las cifras exactas 252.271 y 83.712 **no se han reproducido** |
| L*, TTT, W, Wp, HSI, H y comprobador de equivalencia | Escritos aquí desde cero |

El generador se ajustó solo con las cifras publicadas de los dos métodos del proyecto, antes de ejecutar ningún rival. Parecido por lote de 200:

| | Publicado (13003133) | Aquí, media de 5 lotes |
|---|---:|---:|
| Anterior | 252.271 | 259.624 |
| Compacto | 83.712 | 72.381 |
| Ahorro | 66,8 % | 72,1 % |

También se repite que tres familias salen bien a la primera y dos necesitan corrección siempre.

## Qué grado de certeza tiene cada cosa
- **Demostrado (matemática conocida):** con respuestas fieles y una cota verdadera, W, Wp y HSI garantizan la equivalencia. El certificado compacto recorre los mismos caminos y usa identificadores que cumplen la condición de HSI.
- **Medido en simulación:** todas las cifras. Cero errores en 1.000 autómatas con 13 variantes, y cero en 6.363 autómatas pequeños (una cuarta parte de todos los de hasta 3 estados, 2 etiquetas y reglas `x`, `xA`, `Ax`) con 15 variantes.
- **Supuesto:** que mis autómatas se parecen a los 200 originales y que la cota de 7 estados es cierta.

## Límites
- El margen exacto puede cambiar con los autómatas originales. La coincidencia con HSI no depende de ellos, aunque la comprobé con mis modelos.
- El TTT es una versión simplificada: acorta los discriminadores al dividir una hoja, sin todo el mecanismo original. No se probaron L#, SPY ni SPYH.
- Los estándar reciben las mismas ventajas que el compacto: compartir prefijos y leer la respuesta completa. Una librería corriente, sin esa adaptación, gastaría más.
- El rival se eligió entre variantes con un lote de desarrollo aparte. Antes hubo una prueba de 60 autómatas de ese lote. Las variantes H+ y «compacto al azar» se añadieron después de ver esos datos y no deciden el veredicto.
- El criterio quedó en un archivo local con SHA-256, no en un registro externo.
- Contar consultas premia las palabras largas; por eso se dan también los símbolos.

## Antecedentes
La búsqueda fue breve, no una revisión completa. No hay base para declarar novedad del certificado compacto. HSI usa una «familia separadora»: un conjunto de pruebas por estado, y cada pareja de estados comparte una que los distingue. Es la condición que exige `compact_check.py`.
- [New Fault Domains for Conformance Testing of Finite State Machines](https://arxiv.org/pdf/2410.19405): relación entre W, Wp, HSI, H y SPY.
- [Tesis de Soucha sobre aprendizaje y prueba de máquinas de estados](https://etheses.whiterose.ac.uk/id/eprint/24370/1/190616_Soucha_LearningFSM.pdf).
- [Selecting test sequences for partially specified nondeterministic FSMs (1994)](https://www.site.uottawa.ca/~bochmann/Curriculum/Pub/1994%20-%20Selecting%20test%20sequences%20for%20partially-specified%20nondeterministic%20finite%20state%20machines.pdf): identificadores armonizados.

## Siguiente paso
Sustituir el núcleo por TTT + Wp con orden al azar y dejar de presentar el 66,8 % como avance frente al estado de la técnica. Si aparece el ZIP, repetir con `worlds.py` y la semilla 13003133: basta cambiar `mundos.py`.

## Cómo repetirlo
`PREREGISTRO.md` (criterio), `CONGELADO_RIVAL.md` (rival elegido), `final.sh` (lote final), `analiza.py` (intervalos), `identidad.py` (coincidencia con HSI), `pequenos.py` (autómatas pequeños). Datos por autómata en `resultados/`. Huellas en `SHA256SUMS`.
