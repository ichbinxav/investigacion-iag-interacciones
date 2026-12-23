# Criterio de selección, congelado antes de ejecutar (2026-12-22)

- Subconjunto: las **primeras 800 preguntas** del orden canónico `choose()` del propio banco,
  es decir `sorted(rows, key=sha256('LXVIII-20261222-'+id))[:800]`.
- Por qué ese orden: es un hash, así que la permutación es pseudoaleatoria respecto a dominio,
  longitud y dificultad (muestra no sesgada); y es **exactamente el prefijo** que usa la lógica
  de reanudación de la campaña, de modo que el emparejado batch=2 coincide con el del barrido
  completo y los registros son comparables bit a bit.
- Políticas: las 19 sin medir (L, A, C, D, prior, crossfit, bm25_docs, A_bm25, A_tfidf, A_rrf,
  B_bm25, B_tfidf, B_rrf, F, G, H, I, J, K). full y E ya tienen 3.205; B tiene 1.562 >= 800.
- Presupuesto: 19 x 800 x 0,385 s/pregunta = 5.852 s ~ 1 h 38 min (tope declarado: 2 h).
- Banco: work/audit_interacciones/IX_Lanzar/questions.jsonl.gz (sha256 9c561b7b...), que es el
  que declara config.json de la campaña. La copia Leonardo_LXVIII es una versión anterior:
  mismos ids, mismas preguntas y mismos planes compartidos, pero SIN los planes E..L.
- No se cambia el criterio después de ejecutar.

## Revisión del plan de ejecución (05:17, ANTES de conocer ningún resultado nuevo)

El Mac dejó de estar libre: con otros procesos en marcha el ritmo real con batch=2 osciló
entre 0,35 y 2,29 s/pregunta (carga 1,8 -> 4,0). Dos decisiones:

1. **Se mantiene batch=2.** Medido: con batch=8 cambian 14/64 respuestas y con batch=16, 17/64
   (padding en bfloat16 sobre MPS). full.jsonl y E.jsonl se generaron con batch=2, así que
   subir el lote mezclaría el efecto de la política con un efecto de lote. Comparabilidad
   antes que velocidad.
2. **Barrido en rueda, no política a política.** Tramos de 50 preguntas: las 19 políticas
   avanzan el mismo tramo antes de pasar al siguiente. Así, se pare donde se pare, queda una
   tabla completa con la misma N para todas. N no se elige a dedo: es el mayor múltiplo de 50
   que las 19 políticas completan dentro del tope de 7.200 s de cómputo. El orden del
   subconjunto (prefijo del orden congelado) no cambia.

## Resultado de la ejecución

- Parada limpia por presupuesto a los **7.215,8 s** (2 h 00 min) tras completar el tramo 350.
- **N final = 350** preguntas, completo y simultáneo en las 19 políticas (8 de ellas tienen 400
  por los tramos ya sembrados en las pruebas de coste; el análisis usa 350 para todas).
- 6.340 generaciones en el barrido + 760 previas = 7.100 en total, a 1,138 s/pregunta de media.
- Verificación de equivalencia: mis registros coinciden **byte a byte** con los de la campaña
  para los mismos ids (comprobado en L y full, 8/8, y confirmado luego en C).
- Ficheros por pregunta: resultados/<politica>.jsonl, mismo formato que los de la campaña.
- Tabla agregada: resultados/resumen.jsonl (N=350) y resultados/resumen_N300.jsonl (N=300).
- Cruce cobertura x acierto: resultados/cruce.json
