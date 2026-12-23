# El selector en un banco que no había visto (MuSiQue)

> **Corregido tras la revisión (23-12-2026).** Las cifras se reproducen y las conclusiones se mantienen. Precisiones:
> - **Readaptar con 200 preguntas cumple la garantía mandando el 92,5 % del contexto:** recupera la seguridad, no el ahorro. En otras 300 tandas de 200, los fallos van de 1,7 % a 10,6 %.
> - Mandar solo lo necesario sería el 12,9 % de los tokens, no el 12 %. Se miden 1.488 preguntas, no 1.500.
> - **Desviación:** los intervalos usan 2.000 remuestreos por grupos, no los 10.000 que decía la enmienda.
> - De «los 24 casos» calibrados que cumplen, 8 son triviales porque mandan el 100 %.
> - El 61 % de las preguntas de medir comparte algún párrafo necesario con alguna de entrenar.
> - Criterio D con el azar de la calibración: −0,6 % [−4,0 a +2,6]. Sigue sin aportar.


23 de diciembre de 2026. [Criterio escrito antes de leer el banco](ENMIENDA_2.md). 3.000 preguntas de la mitad de desarrollo: 1.000 para entrenar, 500 para calibrar y 1.488 para medir. Cada pregunta trae 20 párrafos y necesita 2,3 de media. [Programa](medir_musique.py), [salida](medida_musique.txt).

## En corto

- **La garantía funciona y hace falta.** Sin adaptar nada, el sistema promete un 5 % de fallos y falla un 25 %. Recalibrando solo el umbral con 200 preguntas nuevas, vuelve a cumplir.
- **El ahorro aquí es pequeño: un 22 %** con garantía del 5 %. Yo había escrito que haría falta llegar al 40 %. **No se cumple.**
- **La regla de parada no aporta nada frente al rival fijo bien hecho** en este banco (−0,6 %, con el cero dentro del intervalo).
- **Los rasgos de segundo salto no ayudan aquí;** con garantía del 2 % incluso estorban.

## Los cinco criterios

| Criterio | Resultado | ¿Cumple? | Mi pronóstico |
|---|---|---|---|
| **A.** Sin adaptar, ¿se nota? | Promete 2 % y falla 10,4 %; promete 5 % y falla 25,1 % | Se rompe | Acertado |
| **B.** Readaptar es barato (200 preguntas, garantía del 5 %) | 3,5 % de fallos, dentro del límite | **Sí** | Acertado |
| **C.** Aprende y ahorra (como mucho el 60 % de los tokens) | Manda el 78,0 %, con 4,7 % de fallos | **No** | Fallado: esperaba 45–60 % |
| **D.** Parar ahorra al menos un 5 % frente al fijo mezclado | −0,6 % [−1,5 a +0,3] | **No** | Fallado |
| **E.** El buscador viejo recalibrado manda como mucho un 15 % más que el nuevo | +16,4 % [+15,5 a +17,3] | **No**, por poco | Acertado |

## Qué enseña

1. **El ahorro lo pone el buscador, y el nuestro es flojo para este banco.** MuSiQue está hecho para que los párrafos de los saltos siguientes no se parezcan a la pregunta. Mandar solo lo necesario sería el 12 % de los tokens; nosotros mandamos el 78 %. Todo ese hueco es calidad del buscador.
2. **La capa de garantía sí es sólida.** Se cumple en los 24 casos calibrados en el banco nuevo, avisa cuando se usa sin adaptar y se recupera con pocas preguntas etiquetadas.
3. **La garantía es de media.** Con 3 y 4 saltos falla el 8–10 %, y con 2 saltos el 2,6 %.
4. **BM25 tampoco puede aquí:** para garantizar algo tiene que mandarlo todo.

## Qué cambia en el plan

- Dejar de presentar la regla de parada como fuente de ahorro. Vale por la garantía y por avisar de los cambios.
- El ahorro hay que buscarlo con un buscador mejor, propio o de fuera, y medirlo siempre con preguntas nuevas.
- Las 1.488 preguntas de medir ya están vistas una vez. Cualquier mejora se valida con otras de las 6.900 que quedan sin tocar.

## Límites

Mide evidencia conservada, no respuestas. Un solo reparto de preguntas. Buscador pequeño, entrenado con 1.000 preguntas. La copia del banco es de terceros.
