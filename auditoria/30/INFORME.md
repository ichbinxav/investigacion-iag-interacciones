# Auditoría 30 · `wl28_salida` (capa de salida del 7B, 337 MB)

23-12-2026. Nada de lo existente se ha tocado. Lo nuevo está en `auditoria/30/`.

## Veredicto

**El resultado principal se sostiene.** Con otro código y otra semilla, la razón de KL de WL28 frente a Q5_K calibrado sale 0,514 [0,500; 0,528] en los seis idiomas y 1,228 [1,185; 1,292] fuera. Las 23 huellas de `CONGELADO.sha256` y `RESULTADOS.sha256` cuadran. Leyendo el archivo real, la pérdida de 21.760 predicciones del examen coincide con la guardada (diferencia máxima 0,00002).

**Falta contar un daño que la media tapa:** WL28 penaliza de forma sistemática las palabras cuya fila se quedó en Q4_K. La sección 66 no lo dice.

## Fallos

**Grave: ninguno.**

**Medio**

1. **Sesgo contra las palabras no protegidas.** Subida de pérdida cuando la palabra verdadera no tiene fila en Q6_K, en milésimas de nat (`condicional.py`):

   | WL28 menos… | Seis idiomas (3.137 casos, 5 %) | Fuera (9.709 casos, 38 %) |
   |---|---:|---:|
   | Q5_K calibrado | +14,5 [6,1; 26,1] | +7,1 [4,4; 9,7] |
   | **Q4_K calibrado** (30 MB menos) | **+11,3 [7,2; 16,8]** | **+5,5 [4,5; 6,6]** |

   En esas palabras WL28 es peor que no proteger ninguna fila. Q5_K calibrado no muestra ese sesgo frente al original (−2,2 [−7,0; 2,5]). Es un análisis hecho con el examen ya abierto. El efecto es pequeño: 1,5 % de perplejidad en el 5 % de los casos.
2. **Falta un rival sencillo en el examen.** El criterio 2 dice que «las filas elegidas aportan», pero solo compara con no proteger ninguna. En el primer desarrollo (formato propio, 30.000 filas), contar palabras quedaba cerca: la razón de KL de la sensibilidad frente a contar es 0,89 [0,82; 0,97]. La fórmula aporta un 11 %; casi todo viene de proteger las palabras frecuentes. Con los formatos finales no se midió.
3. **El ruso tiene causa medible.** Solo el 22 % de las palabras verdaderas en ruso cae en filas protegidas, frente al 89–99,6 % en los seis idiomas y el 61 % en código. No es un caso raro: pasará en cualquier escritura sin calibrar.

**Leve**

4. `IAG_TODO_LO_UTIL.md`, línea 120, dice «Q5_K» a secas. Debe decir «Q5_K calibrado, reimplementado por nosotros». También falta que Q6_K calibrado (447 MB) es mejor: la KL de WL28 es 1,62 veces la suya.
5. La sección 66 dice que velocidad y memoria no se han medido. Se midieron después en `agentes/velocidad_salida`, sin ventaja de velocidad demostrada frente a Q5_K.
6. El archivo no da exactamente lo mismo que su simulación de desarrollo (mediana 0,00016 nat, máximo 0,08). Posible causa, sin comprobar: uno se calculó en CPU y la otra en GPU. No afecta al examen, que leyó el archivo.

## Mejoras

| Mejora | Antes | Después | Estado |
|---|---|---|---|
| **Sumar 0,04 a las puntuaciones de las filas Q4_K** (un número, sin bytes apreciables). Elegido solo en desarrollo; quitando un idioma sale entre 0,03 y 0,045 | Sesgo en no protegidas: +17,0 [8,8; 29,5] dentro; +9,4 [4,9; 13,5] fuera | +0,3 [−7,7; 13,0] y −0,7 [−5,2; 3,4] | **Medido** en 21.760 predicciones |
| **Reservar el 30 % del cupo Q6_K a los identificadores más bajos del vocabulario**, mismos bytes | KL ×1.000 fuera: 1,50; dentro: 0,64 | Fuera: 1,31; dentro: 0,68 | **Previsto, no medido** |

- **La suma de 0,04 corrige el reparto, no la calidad media.** En el total, la pérdida baja 0,34 milésimas fuera [0,12; 0,59] y sube 0,12 dentro [0,02; 0,23]. El desvío cuadrático frente al original no cambia de forma demostrada.
- **El reparto nuevo es un intercambio.** Mejoran ruso (2,17 a 1,77) y código (1,23 a 0,69); empeoran japonés (1,41 a 1,62) y chino (0,91 a 1,06). Dejando fuera cada idioma calibrado, la KL prevista baja de 2,12 a 1,94. La previsión acierta la bajada real del examen con un exceso del 7 al 31 % y se reescala con ella. El 30 % es un punto razonable de la curva, no un óptimo: lo miré con el examen abierto.
- **Probado y descartado:** corregir cada fila con una fórmula cerrada a partir del paso de cuantización. Se pasa de largo (−24,9 dentro) y empeora el desvío cuadrático.

## Qué ayuda a PHI CORE

- **Ayuda:** comprobar siempre el daño por separado en lo protegido y lo no protegido. Una media buena puede esconder un sesgo contra lo raro.
- **Ayuda:** reservar parte del presupuesto a lo no visto al calibrar, y tener «contar frecuencias» como rival obligatorio.
- **No ayuda:** WL28 ahorra un 0,8 % del modelo. No añade razonamiento, memoria ni aprendizaje, y la idea ya está publicada.

## Lo que falta

- Medir con los pesos originales el reparto del 30 % y el rival de contar palabras, con textos nuevos y el criterio congelado antes. Los pesos no están en disco.
- Medir la KL con la suma de 0,04: sin los pesos solo pude medir pérdida y desvío.
- Comparar con archivos escritos por llama.cpp.

## Qué he ejecutado y qué no

- **Ejecutado:** huellas, `condicional.py`, `sesgo.py`, `evalua_sesgo.py`, `sens_examen.py` y `reparto.py`; las salidas están al lado en `.txt`.
- **Solo leído:** `medir3.py`, `analisis3.py`, `formatos.py`, `archivo2.py`, `construye3.py`, `desarrollo3.py`, `estados.py` y los programas de textos.
- **No mirado:** `formatos.py` contra el código C, la generación de los estados, el parecido entre textos de calibración y examen, y el detalle de las versiones 1 y 2.

Para repetir: `sesgo.py desarrollo 2 0 19 TMP`, `sesgo.py examen 4 0 19 TMP` y `sens_examen.py TMP` hasta que digan 19 de 19 y 38 de 38. Después, `evalua_sesgo.py TMP` y `reparto.py TMP`.
