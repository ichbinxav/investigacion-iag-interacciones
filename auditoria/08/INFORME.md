# Auditoría 08: `phi/dinamica` y `phi/reconstruido`

## Veredicto

**Los números guardados son de verdad: todo lo que he vuelto a ejecutar sale idéntico, salvo los tiempos.** Fallan varias frases que se sacan de ellos. La más importante: en PHI‑150/153 lo que ayuda es **salir a un rango amplio**, no elegir el experimento. Una lista fija de cinco sitios, escrita de antemano, empata con elegir.

## Fallos

### Graves

1. **PHI‑153 compara con un rival flojo.** `phi/INFORME.md` dice «con más ruido, elegir gana claramente al principio». Solo gana al azar uniforme. En 400 universos nuevos, con ruido 0,001 y tras 2 experimentos: elegir 88,8 %, azar 61,8 %, extremos al azar 82,0 % y **lista fija 90,2 %**. Elegir menos lista fija: −1,5 ± 2,6 puntos. (`salida_phi150.txt`)
2. **Las falsas alarmas de PHI‑152 están muy por debajo de lo real.** Se publican 8 en 200.000 pasos. En 400 universos nuevos salen **174 en 400.000**, unas 11 veces más por paso. Van a rachas: 106 son de un solo universo. Casi todas (172 de 182) vienen de universos con la ley mal elegida.

### Medios

3. **El aviso de «la ley no está en la lista» conocía las respuestas.** El diccionario de `08_fuera_biblioteca.py` (función `extra`) incluye justo lo que falta en tres de sus ocho leyes: retardo 3, x·u y la deriva lineal. Por eso avisa el 100 %. Con leyes que no se previeron, sus tres avisos juntos detectan 1 de 40 (seno rápido del valor previo, con un error 1,7 veces el ruido) y 32 de 40 (entrada saturada). (`salida_nucleo.txt`)
4. **«Empata con una secuencia fija» es falso cuando el ruido está en la medida.** El propio `res_06.json` ya lo mostraba. En 2.000 universos nuevos y con 80 experimentos, elegir gana por **+8,5 ± 2,2 puntos**. También gana (+8,9 ± 2,2) a otra secuencia que busqué a propósito con ese ruido. Con ruido en el sistema sí es casi empate (+1,6 ± 2,0).
5. **«Igualados a 5 % de falsas alarmas» no estaban igualados** (`07_alarmas.py`): el umbral simple salía al 2,4–2,8 % y CUSUM al 5–6,4 %. La conclusión aguanta con menos ventaja: con ruido 0,1, retraso mediano 12 contra 9, no 12 contra 8,5.
6. **PHI‑146, «ninguna falsa»**, depende de quitar coeficientes menores de 0,01. Ese corte funciona porque se sabe que los verdaderos son de 0,1 o más. Sin él hay 34 falsas con 60 observaciones. El informe menciona el corte, pero no esto.

### Leves

7. `01_cuentas.py` llama «pasos seguidos sin alarma garantizados» a 1/cota = 134. No garantiza nada: es una cota del tiempo **medio** entre alarmas.
8. PHI‑150 usa BIC sin cobrar por elegir entre 793 fórmulas. Por eso se queda parado en el 88–92 % aunque se añadan experimentos.

## Mejoras medidas

| Mejora | Antes | Después | Programa |
|---|---|---|---|
| Aviso que descuenta la inseguridad de la ley lejos de lo visto | 387 falsas en 1,2 millones de pasos | **52**; detecta los mismos 1.200 cambios de 1.200, con el mismo retraso | `alarma_con_palanca.py` |
| BIC que cobra por el número de fórmulas (400 universos nuevos, tras 5 experimentos elegidos) | 89,8 % con los dos ruidos | **94,2 %** (ruido 0,00001) y **95,2 %** (ruido 0,001) | `phi150_corregido.py` |
| Redes: marcha atrás y contraste corregido, sin corte a mano (60 observaciones, redes nuevas) | 36 falsas; 456 de 480 fórmulas exactas | **0 falsas; 480 de 480**. En las redes originales, 34 → 3 | `redes_marcha_atras.py` |
| Campo de 32 nodos sin dar los vecinos, si todos comparten ley (ruido 0,05) | 63 % de nodos exactos con 200 fotos | **99 de 100 campos enteros con 15 fotos** | `campo_misma_ley.py` |
| Aviso general con senos y cosenos al azar, en vez del diccionario (entrada saturada) | 32 de 40 | **40 de 40**; falsos avisos, 2 % | `fuera_no_previstas.py` |
| CUSUM con errores recortados, ruido de colas pesadas (0,1) | retraso mediano 15 | **11**, con menos falsas alarmas (2,7 % contra 4,9 %) | `alarmas_igualadas.py` |

**Límites de estas mejoras**
- El contraste de redes pierde conexiones con pocos datos: con 20 observaciones encuentra 957 de 1.440, y el original 1.106.
- La ley compartida del campo es un supuesto. Con 4 nodos distintos y 15 fotos avisa las 100 veces de 100, pero señala 315 de los 400 nodos distintos.
- El CUSUM recortado va peor con ruido normal (12 contra 9) y no mejora con ruido 0,05.
- El aviso general tampoco ve bien el seno rápido (5 de 40).

**Lo que probé y no sirvió:** empezar con la secuencia fija y seguir eligiendo (con ruido de medida), y además descontar lo que el rival absorbe al reajustarse (con ruido en el sistema). Desde 20 experimentos, ninguna mejora el original. La segunda con ruido de medida no terminó en 40 segundos: queda sin medir.

## Para PHI CORE

**Ayuda:**
- Salir pronto a un rango amplio, con una lista fija como arranque y como rival obligatorio. Elegir por desacuerdo se justifica cuando hay ruido en la medida.
- Usar la inseguridad de la ley también al decidir si algo ha cambiado. `phi_core/lenguajes/continuo.py` ya la usa al predecir (línea 274), pero la comprobación de la línea 571 divide solo por el ruido. Esto lo he leído, no ejecutado.
- Probar si varias partes comparten ley, siempre con un aviso de partes distintas.
- Un aviso general de «no lo sé», examinado con leyes que quien lo programa no haya previsto.

**No ayuda:** más repeticiones de Hénon, PHI‑36 o PHI‑140. La respuesta está en la lista que se les da y ya salen al 100 %.

## Qué he ejecutado y qué falta

- **Ejecutado, idéntico:** `01`, `02`, `03`, `09`, `10`, `phi140_146.py`; de `05`, el umbral y uno de los dos mapas; de `07`, «cotas» e «igualados»; de `06`, el ajuste y dos filas con ruido de medida. Las cifras de PHI‑150, 152 y 153 salen iguales con mi programa.
- **Solo leído:** `04` entero, el resto de `05` y `06`, la tabla grande de `07` y `08` completo. Pasaban de 40 segundos con el Mac tan cargado. La cifra «antes» del campo es la guardada en `res_04.json`.
- **La secuencia fija repite 40 entradas.** Con 160 o más experimentos es un rival más débil de lo que podría ser.
- **Falta** un aviso que vea el seno rápido, y probar todo esto con datos reales. Aquí todo es simulación.
- No he tocado ningún archivo original.
