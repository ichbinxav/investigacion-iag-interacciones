# LIV — rama comercial experimental
Base: ZIP LIII adjunto, extraído sin modificar el original. Huella en original.sha256.

Primera aplicación: decisiones binarias con comprobaciones comprables individualmente, costes heterogéneos y umbral fijo. El DP minimiza coste esperado bajo independencia y probabilidades conocidas; la decisión final coincide exactamente con la de todas las comprobaciones. No garantiza verdad externa ni optimalidad bajo dependencia. Es programación dinámica clásica, no novedad acreditada.

300 instancias sintéticas, ocho comprobaciones, umbral cinco. Comparadores: adquisición completa, orden fijo, barato primero, probabilidad positiva/coste, probabilidad negativa/coste. La evaluación enumera las 256 realizaciones por instancia. Ahorro frente al mejor comparador heurístico medio: 8,91% costes heterogéneos, 7,87% costes iguales, 0,01% positivos raros. No son datos de clientes. Se reprodujeron además 3072 verificaciones exhaustivas del certificado binario histórico de LII. Los datos originales de votos no están incluidos en el ZIP; no se repitió su evaluación real.

Siguiente paso: comparar con algoritmos de stochastic Boolean function evaluation y k-of-n testing, obtener trazas de costes reales, probar modelos dependientes y lotes, evaluar IA y laboratorios. No se han completado los 30 nichos ni los cinco benchmarks reales del programa comercial.

Reproducción: python benchmark.py (biblioteca estándar). synthetic.csv contiene las 300 instancias agregadas por política; la semilla está fijada en el script.
