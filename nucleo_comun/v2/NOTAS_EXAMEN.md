# Notas para sellar el examen de la versión 2 (23-12-2026)

Vienen de la otra conversación (selector_contexto/RESULTADO_*.md, tras su revisor) y de las dos tandas de agentes.

1. **Fallo en documentos = falta evidencia necesaria.** Medido por ellos con un modelo de 0,5B: con BM25 de dos documentos acierta el 63,9 % con la evidencia entera y el 28,2 % sin ella (203 preguntas).
2. **Intervalos de coste:** deben contar el azar de calibrar, no solo el de medir. Repartir de nuevo calibración y medida.
3. **Si se miden respuestas:** regla estricta; «contiene la solución» infla las preguntas de elegir entre dos.
4. **MuSiQue:** el 61 % de las preguntas comparte un párrafo necesario con otra. Remuestrear por grupos conectados, y repartir desarrollo y examen sabiendo que no son independientes del todo [REVISAR antes de sellar].
5. **Rivales de documentos:** BM25 solo es injusto (distractores elegidos por parecido). Incluir BM25 en dos pasadas y enlace con umbral; dejar al rival fijo mezclar k y k+1.
6. **Riesgo por grupo reconocible** (tipo de pregunta, procedencia), no solo de media.
7. **Techo antes de abrir:** si el techo de ahorro en desarrollo frente al mejor rival no llega al 5 %, ese examen no se gasta.
8. **«Gana en al menos dos de cuatro»:** nivel 1/60 por aplicación.
9. **«dev» de MuSiQue:** un único fin (prueba de cambio).

## Añadido a las 12:45, por encargo trasladado desde la otra conversación

- **Objetivo del examen:** decir qué componente concreto da una ventaja propia frente a un rival fuerte, cuánta y a qué coste. Si ninguno la da, decirlo claro.
- **No añadir piezas después de ver un examen.** Resultados caso a caso, con derrotas y regresiones.
- **Definición de fallo que llega por texto pegado (sin confirmar aquí por el dueño):** fallo principal = respuesta final incorrecta según una rúbrica fijada antes, con equivalencias semánticas; aparte, evidencia perdida, abstenciones y respuestas correctas con contexto completo que empeoran al recortar. Mi núcleo mide evidencia: con un modelo de 0,5B no puedo acreditar la respuesta final, así que en documentos el examen medirá «evidencia perdida» y se dirá que NO es la medida principal.
- **Correcciones a mi resumen:** (1) el certificado necesita hipótesis verificables en cada sistema, no vale solo; (2) cámaras y sensores no se descartan, solo se priorizan después; (3) el techo de ahorro en desarrollo orienta, no demuestra imposibilidad: solo descarta si es una cota válida con todos los costes.

## Decisiones tomadas mirando la aplicación (lista de ajustes manuales, Galaxy Zoo)
- Ninguna en el adaptador: `ad_galaxias.py` copia `ad_votos.py` cambiando 10 respuestas por 3 y la carga de datos. No se ha ejecutado con resultados antes de congelar.
- En `aprende` de la versión 2 existe un parámetro `propuesta` (familia de reglas sugerida a mano). Para Galaxy Zoo debe ir vacío o con una propuesta general que no salga de estos datos; si se usa la de votos de CIFAR («ventaja»), se declara como conocimiento traído de otra aplicación.
