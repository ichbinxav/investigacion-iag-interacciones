# Criterio, escrito antes de medir (23-12-2026)
Problema: se lanzan N=40 respuestas a la misma pregunta y se entrega la más votada. ¿Cuántas hay que terminar?
Referencia: la más votada de las 40. No se mide si la respuesta es verdadera, solo si es la misma.
Datos: (S) sintético con mezcla supuesta 60 % fácil, 30 % media, 10 % difícil y longitudes lognormales, más largas si la respuesta es minoritaria; (H) 40 primeros votos humanos reales por imagen de CIFAR-10H. H no son votos de un modelo de lenguaje.
Ajuste y examen separados. Coste: tokens generados (S) o votos (H). Espera: pasos de generación. Anular cuesta 20 tokens por respuesta viva.
Reglas: exacta; margen de teorema con riesgo 1 % por pregunta, sin datos; rivales: k fijo ajustado, margen ajustado al 1 % medio (95 % de confianza), Adaptive-Consistency (0,95 y 0,99) y PPR (0,01).
1. Exacta: 0 cambios de respuesta. Un solo cambio es fracaso.
2. Margen de teorema: en CADA grupo (fácil, media, difícil, empate 20-20 y H) la tasa de cambio es <= 1 %.
3. Exacta lanzando las 40 a la vez y anulando: ahorra >= 25 % de tokens frente a terminar las 40, sin más espera.
4. Margen de teorema frente al rival más barato que cumpla el 2 en todos los grupos: gana si gasta >= 5 % menos tokens en S.
Predicción: 1 y 2 se cumplen; el margen ajustado gasta menos que el nuestro en la mezcla, pero incumple en los difíciles.
5. Aviso: aplicar el margen por orden de llegada (las cortas primero) rompe la garantía. Éxito de la comprobación si se encuentra un caso con > 1 %.
