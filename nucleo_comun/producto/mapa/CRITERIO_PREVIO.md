# Criterio escrito antes de calcular (23-12-2026)
**Prueba A, candidato 1 (aceptar o rechazar una versión con pocos casos).** Cálculo exacto, sin simulación. Tres problemas fijados: tasa de fallos admisible p0 / inadmisible p1 = 2/5 %, 10/15 % y 1/3 %. Riesgos: 5 % y 5 %.
Rivales: tamaño fijo mínimo; el mismo parando cuando el resultado ya es inevitable; dos etapas optimizadas.
Método: prueba secuencial de Wald truncada, con umbrales calibrados por cálculo exacto; mirando caso a caso y cada 25.
Éxito: en los tres problemas, mirando cada 25, al menos un 25 % menos casos esperados que el MEJOR rival, tanto en p0 como en p1, con ambos riesgos <= 5 %. Se informa también del punto intermedio y del máximo, aunque se pierda.
**Prueba B, solidez del mapa.** Notas 0-4 puestas por juicio en cuatro criterios. 20.000 sorteos de pesos (Dirichlet uniforme) y error de -1, 0 o +1 en cada nota. «Primero sólido» = primer puesto en >= 50 % de los sorteos. «Descarte sólido» = fuera de los 10 primeros en >= 80 %.
