# Criterio de la fase 1 (escrito antes de medir ninguna matriz real)
- Medida principal: error ponderado tr(E H Eᵀ)/tr(W H Wᵀ) con H de 96 ventanas RESERVADAS de `cal` (ventanas 2000-2095), sin compensación entre columnas.
- Referencia: códec actual con su igualación por columnas (4 estados). Presupuesto: 16b+2 bytes por 128 pesos + 2 bytes por columna.
- Un método **gana con claridad** si, sin pasar del presupuesto, baja el error ponderado al menos un 10 % (media geométrica de las 6 matrices) y no empeora en ninguna. Se decide por separado a 2 y 3 bits.
- Solo los que ganan con claridad pasan a modelo entero. Los que usan H completa se comparan solo entre sí y con su control (rejilla de 4 estados con la misma retroalimentación).
- Ya se conocían los resultados en fuente gaussiana sintética (out/gauss.json).
