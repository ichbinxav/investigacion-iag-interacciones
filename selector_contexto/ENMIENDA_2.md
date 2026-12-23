# Enmienda 2: el selector en un banco que no ha visto nunca (MuSiQue)

23 de diciembre de 2026, 11:42. Huella de la enmienda 1: 99b9570c1ada02accf220e35698e146d28282f8ffd7d88c02fee0b052029439b.
Escrita **antes** de leer el contenido del banco. Solo he visto su formato: cada pregunta trae 16 a 20 párrafos con título, texto y una marca de si es necesario, y necesita de 2 a 4.

## Para qué

Es la prueba que pide el plan: conectar el sistema a algo nuevo, darle un presupuesto para aprender y ver si ahorra con garantía. Tres preguntas:

1. **¿Qué pasa si no se adapta nada?** Buscador y umbral aprendidos en HotpotQA y 2Wiki, aplicados tal cual.
2. **¿Cuánto cuesta readaptarlo?** El mismo buscador, recalibrando solo el umbral con 50, 100, 200 y 500 preguntas nuevas con la evidencia marcada.
3. **¿Qué consigue si aprende el banco nuevo?** Buscador entrenado con 1.000 preguntas del banco nuevo y umbral calibrado con otras 500.

## Datos

La mitad de desarrollo de MuSiQue (9.901 preguntas), en solo lectura; la mitad de examen no se toca. Se toman las **3.000 primeras** al ordenar por el SHA-256 de «ENMIENDA2-» más el identificador. De esas, por paridad del mismo SHA-256: 1.500 para **medir** y 1.500 para **aprender** (las 1.000 primeras de ese orden para entrenar y las 500 siguientes para calibrar). Las de medir no se usan para nada más.

Cada párrafo se manda entero. Sus frases se separan por puntuación solo para calcular los mismos rasgos que antes. Los tokens se cuentan con el tokenizador de Qwen.

## Qué se mide

En las 1.500 de medir, con garantías α = 2 % y 5 %: fracción real de preguntas con algún párrafo necesario fuera y fracción de tokens enviada.

- Buscadores: BM25, DENSO, FUERTE y PUENTE, definidos como en la enmienda 1. Los entrenados, en dos versiones: **VIEJO** (el entrenado en los bancos anteriores, congelado) y **NUEVO** (entrenado aquí).
- Reglas: UMBRAL, FIJO y **FIJO mezclado** (puede alternar k y k+1 para clavar el nivel; es el rival justo que faltaba en la enmienda 1). UMBRAL y FIJO se calibran por predicción conforme; el mezclado se compara a igual fracción real de fallos.
- Intervalos: remuestreo de **grupos de preguntas que comparten algún párrafo necesario**, 10.000 veces, semilla 20261223.
- Límite de la garantía: beta-binomial al 95 %, que cuenta el azar de la calibración.

## Qué contaría como éxito

| | Hace falta |
|---|---|
| **A. Sin adaptar, se nota** | Se publica lo que salga. Mi pronóstico es que la garantía se rompe |
| **B. Readaptar es barato** | Con 200 preguntas para recalibrar el umbral, VIEJO-PUENTE con UMBRAL cumple la garantía del 5 % (dentro del límite) |
| **C. Aprende y ahorra** | NUEVO-PUENTE con UMBRAL y garantía del 5 % manda como mucho el **60 %** de los tokens, cumpliendo el límite |
| **D. Parar ahorra frente al rival justo** | A igual fracción real de fallos del 5 %, UMBRAL manda al menos un **5 % menos** que FIJO mezclado con NUEVO-PUENTE, con el intervalo entero por debajo de cero |
| **E. Lo aprendido se reutiliza** | VIEJO-PUENTE recalibrado con 500 manda como mucho un 15 % más de tokens que NUEVO-PUENTE, a garantía del 5 % |

## Pronóstico

A: se rompe, con fallos reales por encima del 10 % a α = 5 %. B: cumple. C: cumple justo, entre el 45 y el 60 %. D: cumple por poco, entre un 5 y un 10 %. E: no cumple; creo que el viejo mandará más de un 15 % de más.

## Límites

Es otro banco académico de preguntas, no un cliente. La copia es de terceros y no declara licencia. No se generan respuestas aquí: mide evidencia conservada. El buscador sigue siendo pequeño y entrenado con poco.
