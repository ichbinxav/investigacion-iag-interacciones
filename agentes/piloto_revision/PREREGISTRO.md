# Prerregistro de la prueba del programa

Escrito el 23 de diciembre de 2026, antes de escribir el código de medida y de ver ningún resultado.
Antes solo se había mirado: que los votos de CIFAR-10H están en disco, y el análisis anterior de `votos_cifar10h/`.

## Qué se compara

Dos semanas, 5 tandas por semana. Mismo número de revisiones por tanda para todos (100 de 400 casos).
Todos los métodos, salvo «azar puro», revisan siempre los casos de la lista «siempre persona».

- **Programa (P):** lista «siempre» + casos de mayor daño esperado + 60 por tanda al azar entre el resto.
  Semana 1: daño = (1 − confianza) × coste. Semana 2: probabilidad de error aprendida en la semana 1
  (confianza y tipo de caso, encogida hacia 1 − confianza) × coste. La regla se congela antes de la semana 2.
- **Rival fuerte (L+):** idéntico (misma lista, misma muestra al azar, mismo certificado), pero ordena siempre por (1 − confianza) × coste, sin aprender.
- **Menor confianza (L):** idéntico, pero ordena solo por confianza.
- **Azar con lista (A+)** y **azar puro (A):** todo el cupo al azar.
- **Menor confianza sin muestra al azar (L0):** todo el cupo a lo de menor confianza; declara «limpio» si los últimos 100 revisados no tienen ningún error grave.

## Datos

- **Simulados**, 6 escenarios: S1 confianza bien calibrada; S2 confianza inflada por igual; S3 un tipo de caso (10 %, grave) falla el 30 % con confianza alta;
  S4 la confianza no informa; S5 el tipo malo de S3 aparece solo en la semana 2; S6 sistema muy bueno (error del orden de 0,3 %).
- **CIFAR-10H:** votos reales. «Sistema» = mayoría de 3 votos humanos de la imagen, confianza = fracción de acuerdo; revisor y árbitro = otros votos de la misma imagen; verdad = etiqueta oficial.
  No es una IA: es un sistema con errores reales. Costes repartidos al azar entre clases en cada repetición.
- **Dígitos de scikit-learn:** clasificador logístico real entrenado con 150 imágenes; 1.600 casos, 10 tandas de 160, cupo 40, 24 al azar. Revisor = verdad (supuesto).

## Criterios (semana 2)

1. **Validez.** El certificado del 95 % (cota de errores que quedan) falla en no más del 5 % de las repeticiones, con margen de 3 errores típicos de simulación, en todos los escenarios, con revisor perfecto y con revisor que omite el 10 % de los errores, corregido con 60 controles. Si falla, no se entrega el certificado.
2. **Frente al azar.** P deja al menos un 20 % menos de coste de errores que A+ en todos los bancos, salvo S4, donde basta con no ser peor.
3. **Frente al rival fuerte L+.** P no es más de un 5 % peor en ningún banco y es al menos un 10 % mejor en S3 y S4. **Si no, el programa sale con la regla L+ por defecto y se dice que aprender no aporta.**
4. **Controles del revisor (CIFAR-10H).** Se comparan controles inventados (respuesta equivocada al azar), errores reales del sistema y errores reales que ya había encontrado una persona. Hipótesis: los inventados y los ya encontrados sobreestiman al revisor y el certificado falla más del 5 %.
5. L0: se cuenta cuántas veces declara «limpio» cuando los errores graves superan la tolerancia (2 %).

Repeticiones: 400 por escenario simulado, 400 en CIFAR-10H, 200 en dígitos. Semillas: 1000 + número de repetición. Todos los métodos ven los mismos casos en cada repetición.
Las repeticiones de CIFAR-10H y dígitos reutilizan los mismos datos: sus intervalos miden el sorteo, no otras poblaciones.
