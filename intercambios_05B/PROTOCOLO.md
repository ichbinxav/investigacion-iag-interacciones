# Intercambio de bits: ¿aporta elegir los cambios en conjunto?

Escrito antes de medir, 22 de diciembre de 2026.

**Modelo:** Qwen2.5-0.5B-Instruct ya comprimido a 2,9998 bits por parámetro de archivo completo (ensayo b3-m15). No es el Qwen 7B de 2,97 bits, cuyo archivo completo nunca se exportó.

**Grupos:** la atención de cada bloque, la red interna de cada bloque y la tabla de vocabulario. Todo se mide con la pérdida final del modelo entero, no con el error de capa.

1. **Sondas individuales** en 24 ventanas de calibración: subir un bit a cada grupo (ya medidas) y bajar un bit a cada red interna y a la tabla.
2. **Método sencillo:** suma los efectos individuales y elige el conjunto de cambios con mejor predicción sin pasar de los bytes de partida.
3. **Método conjunto:** mide de verdad 12 conjuntos de cambios en la misma calibración, los 12 mejores según la suma, y elige el que menos pierde. Así tiene en cuenta cualquier interacción.
4. **Examen:** 128 ventanas de 256 tokens que no se usan para elegir. Se comparan partida, sencillo y conjunto, emparejados por ventana.

**Interacción medida:** efecto real del conjunto menos la suma de los individuales.

**El reparto sirve** si el sencillo mejora a la partida con el intervalo del 95 % excluyendo el cero. **La parte conjunta aporta** solo si además el conjunto mejora al sencillo con el intervalo excluyendo el cero. Si eligen lo mismo, no aporta en este ensayo.

La partición `test` de la campaña no se toca: sigue reservada.
