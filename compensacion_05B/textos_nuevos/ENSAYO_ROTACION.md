# Ensayo exploratorio: ¿cuánto pone la rotación y cuánto la rejilla?

22 de diciembre de 2026. **Los textos ya están abiertos: es descriptivo y no cambia ningún veredicto.** Se fija antes de medir los brazos nuevos.

- **rotB:** Hadamard, compensación y niveles escalares aprendidos en una gaussiana. Es el mismo motor con un solo estado: sin rejilla. Mismos bytes que comps.
- **uniB:** igual, con niveles uniformes.
- Brazos: tres/rot4, tres/uni4, tres/rot3 y wiki/rot4.

**Medida:** parte de la ventaja de comps4 sobre gptqf4 que ya tiene rot4 = ln(rot4/gptqf4) / ln(comps4/gptqf4), con intervalo por textos, en el examen y en noticias.

**Predicción del revisor, a partir del error por matriz:** rot4 frente a gptqf4, −3,4 % con `tres` y −8 % con `wiki`; uni4, −2,1 a −2,5 % con `tres`.

**Para qué sirve:** sin rejilla, cada peso se lee por separado y descodificar es más sencillo. Si la rejilla aporta poco a 4 bits, la versión escalar es mejor candidata a producto. La velocidad no se mide aquí.

**Corrección técnica (17:05):** el primer intento se paró en la capa 0 por un nombre de variable repetido, sin medir nada. Se corrigió y se probó con 2 capas y 16 ventanas; esa prueba no se usa.
