# Núcleo común, versión 1: resultado (23-12-2026)

**Veredicto según el criterio sellado: la generalidad NO queda apoyada.** Se conecta a aplicaciones distintas y cumple el riesgo con datos estables, pero no gasta menos que las mejores reglas sencillas y su aviso de cambios falla en votos.

| Criterio | Resultado |
|---|---|
| 1. Riesgo | Cumple en el examen. En repartos al azar incumplen 1/40 (documentos), 0/40 (selector) y 2/40 (votos) |
| 2. Mejor rival sencillo | Examen: votos y selector empatan (misma regla); documentos **pierde**, 1,123 [1,106; 1,140] |
| 3. Conectar sin tocar el núcleo | Sí: sensores 49 líneas y dígitos 51, frente a 194. Por sentencias, dígitos llega al 32 %. El ahorro no lo pone el núcleo |
| 4. Sin estructura | Mantiene el riesgo y gasta el 96 % y el 99,6 % de la referencia |
| 5. Cambios | Documentos avisa (mediana 427 casos); votos **no** |

Repartos al azar, núcleo entre el mejor rival de cada reparto (elegido mirando el resultado e incluyendo rivales que pasan del riesgo, así que es una vara dura):

| | Mediana | Gana | Empata (hasta +3 %) | Pierde |
|---|---:|---:|---:|---:|
| Votos (40) | 0,931 | 25 | 8 | 7 |
| Selector (40) | 1,037 | 0 | 11 | 29 |
| Documentos (40) | 1,102 | 2 | 4 | 34 |

**Mejoras vistas por el competidor y reproducidas en parte por el verificador:** reglas de dos rasgos (votos, 16-20 % menos) y árboles potenciados con parada óptima (documentos, 15 % en el examen y cerca del 8 % con el mismo presupuesto). No están integradas y el examen ya está usado: hay que confirmarlas con datos nuevos.

Informes: `revision/informe_*.json`, `revision/auditor.json`, `revision/antecedentes.json`. Correcciones: [CORRECCIONES.md](CORRECCIONES.md).
