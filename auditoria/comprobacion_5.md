# Comprobación 5: auditores 25 a 30

23-12-2026. He intentado refutar cada fallo grave o medio y cada mejora. Lo leve, solo por muestreo.

## Veredicto

- **Las cifras de los auditores son reales.** Todo lo que he repetido con sus programas sale igual, salvo una de detalle (28, códec: 0,129 en vez de 0,138).
- **De los tres fallos graves, queda uno.** La sensibilidad de WL22 sigue siendo grave. Pythia y el ahorro del códec son ciertos, pero los bajo a medios.
- **Cuatro cosas no aguantan como estaban contadas:**
  1. *26:* la regla de certeza «131 en vez de 18» no es una mejora. La sección 59.1 ya publicaba 142.
  2. *26:* no es cierto que las cuatro tandas solo se comparen con 11 votos. La sección 59.4 ya incluye 20 votos y pide un rival de igual calidad.
  3. *28:* el reparto corregido no gana siempre. Con un tercer modelo, a 3 bits no se demuestra mejora de KL y la pérdida real empeora.
  4. *30:* sumar 0,04 no deja el sesgo en cero. En posiciones nuevas se pasa de largo, y la calidad media no cambia.

«Ejecutado» quiere decir que lo he ejecutado yo. Mis programas están en `/private/tmp/claude-501/s/366774785156/scratchpad/comp5` (carpeta temporal, puede borrarse).

## 25: ventanas

| Afirmación | Resultado | Prueba |
|---|---|---|
| No se avisa de que leerlo todo casi empata | **Confirmado, medio** | Leído: `ventanas/DEMOSTRACION.md`, líneas 117-120, no lo dice. Cuenta a mano: w=17, k=9, n=128 da 57 y 64. La fórmula de leerlo todo no falla en n = 13, 15, 16 y 17 (`certificado`) |
| «Sin saber nada de la prueba» dice de más | **Confirmado; lo bajo a leve** | Leído: `sweep.cpp`, `Cfull`, es el voraz del Paso 1. El resultado no cambia |

**Mejoras: aguantan.** Ejecutado:
- Certificado con n = 13, 15, 16 y 17: 13,96 millones de cadenas, 0 diferencias.
- Adversario con n = 3 a 15: 252 casos, 0 fallos. No repetí n = 16.
- Los 5 adversarios estropeados se detectan (n ≤ 11).
- `largas_repetible 1500 1`, dos veces: salida idéntica, 600.000 cadenas.
- Tablas: recalculados los 55 casos de n = 12, iguales. Los otros 400 no.

El Paso 8 (leerlo todo) lo he leído y no le veo hueco. No he rehecho la revisión de los Pasos 1 a 7.

## 26: votos de CIFAR-10H

| Afirmación | Resultado | Prueba |
|---|---|---|
| La regla de certeza se juzgó con rondas que no eran las de LII | **Descartado como fallo medio** | 131 y 143 se repiten (`lii.py`). Pero `AUDITORIA_WEIGHTLAB.md`, líneas 2848-2853, ya da 142 con rondas desiguales, 136 con 50 rondas, y dice que hay que afinar rondas y elegir encargos. Queda algo leve: el «como LII» de `PROTOCOLO.md` es inexacto |
| El segundo motivo compara una regla exacta con otra que pierde el 0,5 % | **Confirmado; lo bajo a leve** | Leído. Es así, pero el criterio se escribió antes y la tabla 59.2 enseña lo que se pierde |
| Las cuatro tandas se comparan solo con 11 votos | **Descartado** | La tabla 59.4 tiene la columna de 20 votos (247 frente a 1.000 encargos) y el piloto pide «el número fijo que alcance la misma calidad, no solo 11» |
| El −93,4 % no se puede comprar tal cual | **Confirmado; lo bajo a leve** | 34.012 votos y máximo 51, repetido. Los límites de 59.3 ya dicen que supone encargos llenos y rondas sin coste |

**Mejoras**
- **Comparar a igual calidad: aguanta.** Con programa propio, las 10.000 imágenes y 12 órdenes nuevos: las cuatro tandas gastan 4,83 votos, las igualan 18,0 fijos y ahorran un 73,2 %. Con ventaja 3 y tope 20: 3,42 votos, 12,1 fijos y 71,7 %. Frente a 11 fijos salían 56 % y 69 %. La mejora es de medida, no de la regla.
- **Votos no vistos y etiqueta oficial: aguanta.** `examen.py` repite 72,4 % y 74,5 %. No lo rehíce con programa propio.
- **Regla de certeza: descartada como mejora.** 131 es menos que los 142 ya publicados.
- **Texto 59 propuesto: aprovechable en parte.** Debe citar los 142 y los 20 votos que ya estaban.

## 27: tres ideas y teorema de Interacciones

| Afirmación | Resultado | Prueba |
|---|---|---|
| El ejemplo con f = 2 está mal: es 12 y 11, no 10 y 9 | **Confirmado, medio** | Ejecutado `seis_canales.py`: 4, 7 y 12. Contradice la propia fórmula del texto, Q = C₃ + 2 = 12. Está en los dos archivos |
| «77 de 80 frente a 30» usa un rival flojo | **Confirmado, medio** | Ejecutado con 60 problemas nuevos (semilla 4242): individual 32, individual con intercambios 58, convexa 59, solo redondeo 45 |
| Faltan bytes en el piloto | **Confirmado; lo bajo a leve** | Leído `logits.py` línea 19 y `rapida.py` línea 39: falta el cero de cada bloque. Es menos del 1 % (307,9 → 310,3 MB). La frase «a los mismos bytes» no está en la sección 62 |

**Mejoras: aguantan** el texto corregido (he comprobado la cifra, no todo el texto), la enumeración, el rival justo, los tamaños y la regla de parada con fallos al azar. Esta última: 13,75 → 8,32 lecturas, y coincide con la fórmula conocida de la ruina del jugador. Es un cálculo; no está aplicada a nada.

## 28: WeightLab 22

| Afirmación | Resultado | Prueba |
|---|---|---|
| Pythia: +2,99 % es de 8 ventanas; con 63 es +6,20 % | **Confirmado; lo bajo a medio** | Ejecutado: +6,201 % [4,86; 7,60]. Pero `README_original.md` línea 35 **sí dice** «ocho ventanas históricas» y «no es una evaluación independiente». Quien lo calla es `AUDIT.md:40`. El veredicto «no cumple 2 %» no cambia |
| La sensibilidad borra la diferencia entre matrices | **Confirmado, grave** | Leído `run_model.py:70` y `:81`. Ejecutado con un tercer modelo mini entrenado por mí (semilla 7): correlación por peso 0,25 con la regla original, 0,30 sin ella, 0,91 en unidades comunes. En un modelo real no está medido |
| Una tarea fallida bloquea la campaña | **Confirmado, medio** | Ejecutado con cola falsa: «receipt exists» y 0 filas de test |
| El resumen no compara con BF16 | **Confirmado, medio** | Ejecutado: candidato un 25,6 % peor, `statistical_pass: True` |
| 4 ventanas de calibración cuentan doble | **Confirmado, medio** | Leído: la calibración tiene 12 ventanas y 4 entran dos veces: pesan 8 de 16 en vez de 4 de 12. Efecto no medido |

**Mejoras**
- **Reparto corregido: aguanta a medias.** Tercer modelo, máscara 7, mismos bytes, 64 ventanas de test:

  | Bits | Cambio de KL | Cambio de pérdida real |
  |---|---:|---:|
  | 2,5 | −31,1 % [−32,8; −29,4] | +0,0006 [−0,0038; 0,0047] |
  | 2,75 | −25,8 % [−28,5; −23,0] | +0,0034 [−0,0009; 0,0075] |
  | 3 | **−3,5 % [−7,2; +0,6]** | **+0,0048 [0,0017; 0,0080], peor** |
  | 3,5 | −29,2 % [−32,7; −25,2] | −0,0001 [−0,0033; 0,0032] |

  La KL baja en 3 de 4. La pérdida real no mejora en ninguno. No hay que decir «24 a 51 % en todas».
- **Aguantan:** `--retry` (11 tareas dev y 6 filas de test, con un plan recortado en mi copia para que cupiera en 40 s), lector del contenedor (0 pesos distintos en 4 archivos míos), aviso frente a BF16, tope de escala (0,129 → 0,066, bytes normales iguales) y el texto de `AUDIT.md`.

## 29: WL27 y códec

| Afirmación | Resultado | Prueba |
|---|---|---|
| El ahorro a 4 y 5 bits sale de unir con rectas | **Confirmado; lo bajo a medio** | Ejecutado con otros tres ajustes en escala logarítmica: 4 bits, entre −0,01 y 0,04; 5 bits, entre −0,07 y −0,04; 3 bits, entre 0,31 y 0,35; 2 bits, entre 0,49 y 0,52. El veredicto «hay producto» solo depende de los 3 bits y el informe ya dice que Q5_K gana a 5 |
| WL27 pierde ante rivales calibrados | **Confirmado, medio** | Ejecutado con lector propio y 5.440 predicciones en posiciones que él no usó: +0,60 [0,04; 1,16] frente a Q4_K calibrado, +0,96 [0,49; 1,43] frente a mix_337, +0,78 [0,32; 1,26] frente a Q5_K calibrado. En inglés, nada demostrado |
| El error de pesos ordena, pero no mide | **Confirmado; lo bajo a leve** | Las razones 7,2 y 5,9 frente a 4,1 y 3,6 se repiten. El informe solo afirma que predice el orden, y eso es cierto |
| El experimento del códec no se puede repetir | **Confirmado, medio** | La carpeta `decisivo` no existe. `cuant.py` y `nll_por_ventana.npy` no aparecen en RAIZ hasta 4 niveles; `INFORME.md` líneas 435-436 las da por conservadas |

**Mejoras**
- **Interpolación en escala logarítmica: aguanta.**
- **Comparación con rivales calibrados: aguanta** (arriba).
- **Un número sumado a las filas de 4 bits de WL27: aguanta.** Reajustado por mí en otras posiciones sale 0,245 (él, 0,244). Cambio en los seis idiomas: −0,42 [−0,66; −0,19]. Fuera no está demostrado. Con mi muestra, WL27 corregido ya no queda demostradamente peor que Q4_K calibrado: +0,17 [−0,38; 0,72]; la suya es cuatro veces mayor y sí lo ve.
- **«Un tercio de la ganancia es adaptación al texto»: no se repite.** En mi muestra el control no mejora nada (+0,12 [−0,02; 0,26]).
- **Intervalos agrupados: leídos, no rehechos.**

Las cifras de WL27 y de la suma van en centésimas de nat, casi lo mismo que tanto por ciento de perplejidad.

## 30: WL28

| Afirmación | Resultado | Prueba |
|---|---|---|
| Sesgo contra las palabras no protegidas | **Confirmado, medio** | Ejecutado con programa propio: +14,5 [6,1; 25,9] dentro y +7,1 [4,4; 9,6] fuera frente a Q5_K calibrado; +11,3 y +5,5 frente a Q4_K calibrado. Va en el mismo sentido en los once grupos frente a Q4_K. Son milésimas de nat |
| Falta el rival de contar palabras | **Confirmado, medio** | Ejecutado: 0,761, 0,850, 0,894 y 0,878 con 5.000, 15.000, 30.000 y 47.520 filas. La sensibilidad gana siempre, entre un 11 y un 24 % |
| El ruso tiene causa medible | **Confirmado; lo bajo a leve** | 22 % de palabras protegidas, repetido. La sección 66 ya declara que ruso y código salen peor; esto lo explica |

**Mejoras**
- **Sumar 0,04 a las filas Q4_K: descartada como estaba contada.** Su muestra (posiciones 0, 4, 8…) tenía un sesgo de +17,0; en las 256 posiciones es +12,3. En mis posiciones nuevas, el sesgo sin corregir era +0,3 y con la suma pasa a **−15,4 [−27,0; −5,0]** dentro y −8,2 [−17,5; 0,1] fuera. Estimado para las 256 posiciones: −3,4 dentro y −2,8 fuera; las protegidas de fuera pasan de −2,6 a +2,3. La pérdida media no cambia (−0,03 [−0,25; 0,18]). Reduce el sesgo de media, pero el número está sin afinar y no da calidad.
- **Reservar el 30 % del cupo: descartada como mejora medida.** El propio auditor dice «previsto, no medido» y miró el 30 % con el examen abierto. No la he recalculado. Vale como idea para un examen nuevo.

## Leves, solo por muestreo

Confirmados: formato distinto de las tablas de n ≤ 15 (25); empates 20 y 13 (26); mejora conjunta −3,46 % [−11,0; 0,2] y −0,71 % sin una ventana (27); desborde de la escala (28); `analisis.py` y `servir.py` fuera de `CONGELADO.sha256` (29); «Q5_K» a secas en `IAG_TODO_LO_UTIL.md` (30). El resto de los leves no lo he mirado.

## Lo que falta

- La sensibilidad corregida en Qwen 0,5B. Los modelos mini tienen 1,3 millones de pesos y mi repetición no usa `protect`.
- El efecto por separado de contar doble la calibración.
- WL28 con contar palabras y con el 30 % reservado: hacen falta los pesos originales y textos nuevos.
- No repetí la evaluación del 7B, la memoria, la velocidad, la cuantización del códec, `sens_examen.py`, los 36 contrastes de Qwen 7B ni la bibliografía.
- Las posiciones «nuevas» de WL27 y WL28 son de los mismos 340 textos del examen: comprueban la cuenta y el muestreo, no otros textos.
- Lancé varias tandas en el mismo envío y no puedo asegurar que ninguna coincidiera con otra mía. Una orden tenía tope de 60 segundos en vez de 40; tardó menos de 30 de cálculo por pasada.
- No he abierto `phi_core/universos`, credenciales, OneDrive ni la red.
