# Segunda enmienda: un rival de 4 bits más fuerte

22 de diciembre de 2026, a propuesta de un revisor independiente. Al congelarla hay tres brazos sellados (`wiki/compn4`, `wiki/gptq4` y `wiki/comps3`); ninguna pérdida de estos textos se ha abierto.

**Motivo.** El GPTQ propio (simétrico, sin orden de activación) es flojo: uno reforzado baja su error ponderado reservado entre un 11 y un 29 % en tres matrices. Por ese error, nuestros 3 bits quedan por detrás del reforzado en las tres. Además, el examen anterior ya dio compn3 frente a gptq4 = −0,27 % [−0,60; 0,07], es decir, E2 partía de un empate conocido.

**Brazo nuevo, `gptqf4`** (`wiki` y `tres`): 4 bits y amortiguación 0,01. En cada matriz se queda con el de menor error ponderado **en calibración** entre tres: el GPTQ propio (4,125 bits por peso) y dos asimétricos con orden de activación, grupos fijos de 128 y escala por búsqueda ponderada, con el peso de cada columna entero o recortado a 10 veces la mediana (4,1875 bits; el cero va en 1 byte y cabría en medio). Se decidió así porque el asimétrico solo resultó peor que el propio en el `down_proj` del bloque 2, que tiene una columna con energía extrema. `comps4` ocupa 4,125 y `comps3`, 3,125.

**Criterios añadidos**, misma estadística, calibración `wiki`:
- **F1.** comps3 frente a gptqf4. **La frase «3 bits igualan o ganan a 4» depende de F1, no de E2.**
- **F2.** comps4 frente a gptqf4.

**Correcciones a los textos anteriores** (los archivos congelados no se tocan):
- «Sin mirar ninguna perplejidad» no era exacto. La combinación no se había medido en perplejidad, pero la rejilla de 64 estados sin compensar sí, en WikiText (−23,9 % a 2 bits y −4,3 % a 3), y eso motivó probarla.
- La calibración `wiki` no es «desfavorable»: es solo en inglés, y la de los archivos oficiales no consta. El examen son otros idiomas y artículos recientes del mismo género; solo las noticias salen de él, y se darán junto al veredicto.
- E1 mide 64 estados **con tabla aprendida**: cerca de la mitad de la mejora del error viene de la tabla.
- Los idiomas que empeoren se nombrarán junto a cada veredicto.

`analisis.txt` no se leerá hasta que acaben todos los brazos. El análisis válido es `analiza_f.py`.
Compilación de la rejilla: `c++ -O3 -ffast-math -fno-finite-math-only -mcpu=native -std=c++17 -shared -fPIC motor64.cpp -o libmotor64.so`.
