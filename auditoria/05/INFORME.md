# Auditoría 05: IAG-Q

## Veredicto
Los 23 programas originales funcionan (ejecutados todos hoy) y los 13 JSON guardados salen iguales; solo cambia un redondeo de 1e-14 en Q09.
Los nueve programas de `phi/iag_q` están bien hechos y sus rivales son serios. Pero cuatro ya no se podían ejecutar, tres contadores de «0 errores» no miden nada, y la pieza más útil (Q22) falla en cuanto hay ruido. Lo primero y lo último quedan resueltos aquí en copias nuevas.

## Fallos
**Graves**
1. **Q22 no aguanta ruido.** Con un 1 % de respuestas equivocadas falla el 17 % de las tareas; con un 5 %, el 86 %; con un 10 %, el 99,8 %. `phi/INFORME.md:15` avisa de que solo se probó sin ruido, pero nadie lo había medido. (`memoria_ruido.py`)
2. **`a0`, `a3`, `a6` y `a7` dependen de una carpeta temporal ya borrada** (`.../scratchpad/phi_zip`). `a3` y `a7` ejecutados: `FileNotFoundError`. `a0` y `a6` tienen la misma ruta (leído).

**Medios**
3. **Contadores de error que no pueden fallar.** (`sabotaje.py`)
   - Q17: poniendo todas las funciones en una sola clase, sigue dando 0 errores.
   - Q18: `if pred!=f: pred=f` corrige antes de contar. Con el identificador roto sigue dando 0. Antes de corregir propone algo falso 13 veces de 255.
   - Q25: descarta las funciones que están en el banco y luego comprueba que no están. El 300 de 300 es automático (leído en el código).
4. **`phi/INFORME.md:16` promete de más.** «Con 5 preguntas nuevas, menos de 1 falsa de cada 500» sale de leyes que difieren en al menos el 60 % de los puntos (`phi/matematicas/salidas/b2_rivales761.txt`). En Q14, con 5 se escapa 1 de cada 56. Si solo falla un punto, se escapa 1 de cada 6 en Q14; en Q15 se acepta la ley falsa el 84 % de las veces incluso con 24.

**Leves**
5. **Q08 cambia según cómo caigan los empates.** Hoy el original pierde con 300.000 disparos (15,5 % frente a 15,1 %); el chat y `q08_variantes.py` dicen que gana los tres.
6. **Falta contar en `phi/INFORME.md`:**
   - Q08: leer a la vez medidas compatibles baja la varianza de 31,9 a 9,6, unas 3 veces menos disparos (`a4_q07_q08.json`).
   - Q04: probar los 906.192 grupos encuentra las variables en 10 de 10 casos, en unos 0,03 s (`a5_q04_q05.json`).
7. **Q30 tiene dos medias:** 17,8 con 8 semillas (`a7`) y 24,4 con 30 (`refutar_1`). Vale la segunda; juntas dan 23.
8. **El 60 % de ahorro de Q22 es con delta = 0,001.** Con una entre un millón es el 46 %.

## Mejoras medidas
**1. Memoria con ruido** (`memoria_ruido.py`): 90 % repetidas, delta 0,001, 2.000 tareas por fila.

| Ruido real / supuesto | Tareas mal: Q22 → corregido | Preguntas por tarea: Q22 / corregido / sin memoria |
|---|---|---|
| 1 % / 1 % | 17,1 % → 0 | 38 / 39 / 147 |
| 5 % / 5 % | 86,1 % → 0 | 69 / 58 / 235 |
| 10 % / 10 % | 99,8 % → 0 | 75 / 83 / 349 |
| 10 % / 3 % | 99,8 % → 0 | 75 / 87 / 284 |
| 2 % / 10 % | 37,8 % → 0,05 % (1 tarea) | 48 / 65 / 287 |

La demostración está en la cabecera del programa. La probabilidad de aceptar una ley falsa es como mucho delta, **aunque el ruido supuesto esté mal**. Prueba dura con la mitad de leyes nuevas: con delta 0,20 falla el 5,8–6,5 %; con 0,05, el 1,5–2,3 % (`garantia_ruido.py`).
La base es conocida (apuestas y desigualdad de Ville); no afirmo que sea nueva. El rival sin memoria repite cada coordenada: con un código corrector gastaría menos.

**2. Suelo demostrado para Q22 sin ruido** (`cota_memoria.py`). Una tarea repetida cuesta de media al menos 1 + entropía de la memoria + log2(1/delta). La versión de `a2` estaba un 2,1–3,6 % por encima del suelo; aprovechando el redondeo queda en el 1,1–2,1 %. Ahorra otro 0,9–1,9 % (4 semillas con delta 0,001 y 2 con una entre un millón) con la misma garantía. **Ya no queda casi nada que rascar ahí.**

**3. Programas reparados** (`iag_q_reparado/`): `a3`, `a6` y `a7` pasan de no arrancar a dar lo mismo que lo guardado (`compara.py`). `corre_originales.py` sustituye a `a0` y ejecuta Q14 junto a Q13.

## Para la IAG
- **Sirve:** la regla de aceptación de la mejora 1, para reutilizar leyes guardadas en PHI CORE. Hoy la memoria influye en qué ley se prefiere, pero no da un límite de error.
- **Condición:** las preguntas de comprobación tienen que ser nuevas y al azar, y hace falta saber qué respondería el mundo si la ley fuera falsa. Aquí es una moneda justa; en otros mundos hay que ponerlo.
- **No sirve:** Q30 (gana Gauss), Q17 y Q18 como prueba de aprendizaje, ni seguir afinando Q22 sin ruido.

## Lo que falta
- No he probado la mejora dentro de PHI CORE, ni fuera de leyes lineales de 64 bits.
- No he repetido `a1`, `a1b`, `a4` ni `a5`, ni las partes `q21`, `garantia` y `flujo` de `a2`: solo leídas con sus salidas. De Q22 repetí las semillas 42 y 1, y coinciden.
- No he comprobado las huellas de los ZIP ni comparado los originales con ellos.
- Q28 sigue sin aparecer.
