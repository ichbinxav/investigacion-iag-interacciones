#!/bin/zsh
# Los dos verificadores sobre los ejemplos guardados. Lanzar con turno.sh delante.
cd "${0:A:h}"
for e in ventanas digitos sellado riesgo; do
  echo "$e | python: $(python3 -B verificador.py ejemplos/${e}_problema.json ejemplos/${e}_certificado.json) | js: $(node verificador.js ejemplos/${e}_problema.json ejemplos/${e}_certificado.json)"
done | tee resultados_ejemplos.txt
