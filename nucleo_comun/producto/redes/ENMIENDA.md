# Enmienda, escrita tras la primera pasada y antes de la segunda (23-12-2026)

1. **Error de cuenta.** El certificado sin aprender salía con «fallos» (38 y 103 casos). No es un fallo del teorema: al medir 63 haces, el que falta se conoce por resta y puede ser el mejor, pero el programa solo dejaba elegir entre los medidos. Se corrige eligiendo el que falta. No cambia ningún coste. La primera pasada se guarda en `resultados_primera_pasada.json`.
2. **Dos pruebas añadidas**, que no estaban en el criterio previo (`prueba2.py`, `resultados2.json`):
   - *La celda cambia:* otros reflectores en el examen; órdenes, K y umbrales se quedan como estaban. Espero 0 fallos del certificado, con más coste, y que las reglas calibradas incumplan el 1 %. Si alguna aguanta (<= 1,5 %) y cuesta menos, el certificado pierde ahí.
   - *Energía difusa:* se añade ruido de fondo repartido entre los 64 haces, con total igual al 0, 50, 100, 200 y 400 % de la energía de la señal. El certificado debería encarecerse hasta ser inútil. Busco dónde.
