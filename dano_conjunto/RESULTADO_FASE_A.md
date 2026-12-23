# Daño que no se suma, fase A: qué dicen las medidas que ya teníamos

23 de diciembre de 2026. **Descriptivo y posterior:** usa las 544 medidas ya hechas en `rondas_05B` (Qwen 0,5B, 48 grupos, 64 ventanas). No se ha ejecutado el modelo. [Programa](fase_a.py), [salida](fase_a_salida.txt).

## Qué sale

1. **Tras un cambio grande de reparto, las interacciones existen y son desiguales.** Los grupos no tocados pasan a valer 0,79–0,83 veces lo de antes, pero no todos igual: la dispersión real entre grupos (0,0041 nats) es el doble de la que daría el ruido (0,0019), y se repite entre mitades de ventanas (fiabilidad +0,54 [+0,23 a +0,77]). 14 de 52 grupos se apartan más de dos errores típicos; por azar se esperarían 2,4.
2. **Tras cambios pequeños no se ve nada.** De una ronda a la siguiente la razón es 0,98–1,00 y la dispersión es la del ruido.
3. **Saberlo apenas cambia lo que se elige.** Entre grupos no tocados, elegir los cambios con medidas viejas o con medidas frescas da lo mismo dentro del error: ventaja de volver a medir de 0,002 a 0,008 nats, con intervalos de ±0,025 que incluyen el cero. Lo que hay en juego en ese paso es del orden de 0,015 nats.

## Qué significa

- La parte grande de «la suma promete más que lo real» es un **encogimiento común**, y ese no cambia el reparto: reescalar todos los valores deja la misma elección.
- La parte desigual es real, pero pequeña frente al ruido de 64 ventanas.
- **Medir parejas una a una queda por debajo del ruido.** Si la interacción de un grupo con un cambio de unos 20 grupos tiene una dispersión de 0,004, cada pareja suelta ronda 0,001 nats, y el error de una medida de ese tipo es de unos 0,002. Lo que sí se ve es el efecto **agrupado**: un grupo frente a todo el cambio a la vez. Es lo que ya hace «mover y volver a medir».
- Con estos datos, modelar parejas no tiene de dónde ganar a volver a medir. **Es una estimación, no una medida directa:** nadie ha medido parejas sueltas.

## Qué NO dice

- No dice nada del 7B, ni de 4 bits, ni del códec compensado. Solo un modelo de 0,5B a unos 3 bits con el códec antiguo.
- La prueba del punto 3 tiene poca potencia: podría haber hasta 0,03 nats escondidos.
- No cierra la distancia con EXL3 (un 11–15 % más de error a igual tamaño). El reparto entero mueve mucho menos que eso.

## Lo que falta

1. Medir parejas de verdad en el modelo pequeño (66 parejas de 12 grupos, unos 10 minutos de GPU) para confirmar o tumbar la estimación del ruido.
2. Reproducir el prototipo del reparto certificado, cuando tenga el ZIP.
