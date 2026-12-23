# Fijado antes de medir en los repartos completos (23-12-2026)
Configuración elegida solo con la mitad de desarrollo: `reparto=(.25,.25,.25,.25)` con familia propuesta («completo»); aviso con auditoría 2,5 %/50 %, un aviso falso como mucho cada 100.000 casos.
Medida: los mismos repartos al azar de `rep_*.jsonl` (versión 1 y rivales ya guardados): selector 0-39, documentos 0-19, votos 0-11. Se publica todo.
Mejora si el coste medio baja frente a la versión 1 y los repartos que incumplen el riesgo no pasan del 10 %. Lo demás (sin propuesta, sin dos rasgos…) es desglose.
Aviso: mitad de examen, 40 repeticiones, v1 / corta / variable.
NO es una confirmación: todos estos datos ya se habían usado y las familias propuestas se conocían de antes. Eso toca a los datos nuevos de la versión 2.

## Corrección tras medir 28 repartos del selector (la configuración no cambia)
`repartos.py` encadena las barajas entre semillas, así que mis repartos no eran los guardados y no se podían emparejar. `orden_repartos.py` deduce el arranque real y `mide11.py` lo repite. Los 28 primeros quedan en `selector_rep_sin_emparejar.jsonl`. `nucleo11.py` no se ha tocado.
