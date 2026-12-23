# Criterio fijado antes de comprobar (23-12-2026)

Documento: AUDITORIA_WEIGHTLAB.md, SHA-256 ec36dee31fbe4503c5905980facd51e4db0191912e7b64318d6ad24e2634358c, 3.144 líneas, leído entero.

Un caso entra en la lista solo si cumple una de estas condiciones:
- A. Contradicción: dos líneas afirman cosas incompatibles sobre lo mismo (misma muestra, mismo control, misma unidad).
- B. Anulada sin aviso: una sección posterior la corrige o la supera y en la línea antigua no hay remisión.
- C. Dice más de lo medido: la frase exige un dato, un intervalo o un control que no existe.
- D. Error de cuenta: la cifra no sale de los números que la propia línea o sus datos dan.

Rival fuerte (motivos para descartar un caso, se intenta antes de admitirlo):
muestras o controles distintos; aviso ya presente en la misma sección; redondeo; dos convenciones declaradas.

Estados: VERIFICADO EN DATOS (recalculado desde archivos), VERIFICADO EN EL TEXTO (basta la aritmética o las dos líneas), NO COMPROBABLE (faltan archivos).
Éxito: cada caso lleva línea, texto literal, corrección y estado; los descartados también se publican.
