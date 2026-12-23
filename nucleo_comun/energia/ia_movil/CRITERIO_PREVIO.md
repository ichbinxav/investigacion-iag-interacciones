# Criterio escrito antes de medir (23-12-2026)

**Idea:** el modelo lee todos los pesos en cada pasada. Si se proponen varias palabras copiándolas del propio contexto (búsqueda de n-gramas, ya conocida) y se comprueban en una pasada, una lectura sirve para varias. Pregunta: ¿ahorra algo más decidir en cada paso cuántas proponer, según la probabilidad de acierto?

**Datos:** Qwen2.5 0.5B real, respuesta siempre con la palabra más probable, hasta 96 fichas. 8 tipos de tarea por 12 documentos (públicos, de la carpeta). Ajuste: documentos 0-3. Examen: 4-11. El tipo de tarea no se le dice al método.

**Coste (modelo, no vatios):** una pasada con g propuestas cuesta m + (1-m)(1+g), y 1 sin propuestas. m = parte compartida. Valor principal m = 0,79; además 0,5, 0,7, 0,9 y 0,98.

**Rivales:** (a) una ficha por pasada; (b) el rival fuerte: n-gramas con longitud mínima de coincidencia y número de propuestas fijos, ajustados en los datos de ajuste para cada m.

**Éxito de la regla adaptativa (m = 0,79, examen):** gastar al menos un 5 % menos que (b), con el intervalo del 95 % (remuestreo por documentos) por debajo de 1. Si no, fracasa.

**Meta del dueño:** contar en cuántos de los 8 tipos el mejor método baja de 0,50 respecto a (a). Se cumple si son 5 o más (60 %).

**Suelo:** se calcula por programación dinámica el mínimo posible con ese mismo proponedor sabiendo el futuro.

**Aparte:** tiempo real de una pasada según las fichas que comprueba. Es tiempo, no energía.

## Enmienda, antes de calcular ningún ahorro
La primera generación se cortó por el límite de tiempo tras 4 tipos (corregir, json, resumen, pregunta), que son justo los favorables. Faltaban los desfavorables. Una segunda generación añade traducir, charla, cuento y codigo con 8 documentos en vez de 12: ajuste 0-3, examen 4-7. Los resultados por tipo pesan lo mismo cada uno.

## Anotación después del primer intento
La regla adaptativa salió 1,000 en todo: no proponía nunca. Era un defecto mío: su estado dependía de haber propuesto antes, y al empezar en «sin propuestas» se quedaba ahí para siempre (`simula_intento1.py`). Se cambia ese rasgo por otro observable siempre y gratis: cuántas de las 4 últimas fichas habría acertado la copia. Este segundo intento se hace **después** de haber visto el examen del rival, así que es exploratorio.
