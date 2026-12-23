# Auditoria 21: Interacciones, parte 04 (LXIV)

**Que es.** El ZIP no estaba suelto; esta dentro de `Descargas/OneDrive_1_22-12-2026.zip`. Contiene `Interacciones_LXIV.zip`: lo nuevo es la carpeta LXIV (seleccion de documentos para gastar menos tokens). Lleva anidado LXIII, que no audito aqui salvo sus dos CSV que usa LXIV.

## Veredicto
Las cifras son ciertas y el informe original reconoce casi todos sus malos resultados. He recalculado desde las filas guardadas sus tablas de documentos, frases, generacion, cache y riesgo, y coinciden. Las 62 huellas del manifiesto y las 5 de protocolos cuadran. Las tres pruebas matematicas sinteticas pasan al repetirlas. La demostracion de conjuntos encajados es correcta.
**Pero no hay avance practico**: ningun selector nuevo elegido antes del examen mejora al que ya habia. Dos conclusiones (riesgo y cache) se leen mejor de lo que son.

## Fallos
**Medios**
1. **La "proteccion de riesgo" protege a un rival malo** (`risk64.py`; INFORME_LXIV, seccion 4). El prompt largo acierta 912/1600 en una tarea de dos opciones y el corto 1408. La puerta elegida (umbral 1,5) evita 10 perdidas pero deja 1292 aciertos: 116 menos que usar siempre el corto. El informe da las 10 perdidas y calla la caida. El sesgo del prompt largo ya estaba en la matriz (LXIII); lo nuevo es su efecto en esta puerta.
2. **El ahorro con cache sale de grupos minimos** (`cache64.csv`): 79 grupos de 2 preguntas y 6 de 3. Con minimo 1024 y descuento del 90 % el ahorro es 39,9 % con 2 y 9,3 % con 3. La puerta de `cache64.py` solo mira la pregunta actual, asi que nunca paga por llenar la cache.
3. **`closure64.py` no cumple "exacto para probabilidades no negativas"** (linea 1). Con parejas a cero se para con AssertionError: falla en 4, 29 y 96 de 96 casos con 30, 60 y 90 % de ceros. No afecta a las tablas: el modelo guardado nunca da cero.
4. **`chat64.py` puede devolver la respuesta de otro modelo.** El nombre del modelo tiene un valor por defecto y entra en la clave; dos modelos con la misma cache se mezclan. Reproducido. Las 8 pruebas originales no lo miran.

**Leves**
5. El selector "nuevo" gasta un 0,34 % MAS que LXII (IC95 +0,10 a +0,67 %) y gana 1 pregunta de 2000 (p=1). El resumen lo presenta como ahorro del 50,22 % sin decirlo ahi.
6. El planificador DP gasta un 2,67 % mas que las parejas simples en Wiki, con los mismos aciertos. En Hotpot gasta un 4,7 % menos, pero el selector propio de Hotpot gasta un 43 % menos que el DP.
7. En la tabla Wiki, 65 de 2000 filas pasan enteras y cuentan como acierto; solo se avisa en la de frases. Sin ellas LXII queda en 1926/1935 (99,53 %).
8. De las 176 preguntas de cache, 61 son de las filas de ajuste o corte del selector. Fuera de ellas la evidencia sigue completa (115/115), asi que no cambia la conclusion.
9. En los empates `flow64.py` da el conjunto menor y TEORIA dice que se toma el mayor.
10. `supported()` rechaza siempre "yes" y "no": con la expansion activada, toda pregunta de si o no se paga dos veces.
11. No hay BM25 calibrado en esta tanda: falta ese rival.

## Mejoras medidas
| Que | Antes | Despues | Archivo |
|---|---|---|---|
| Cierre con parejas a cero (0/30/60/90 %) | 96, 92, 67, 0 de 96 | 96 de 96 en las cuatro | `cierre_exacto.py` |
| Cierre con muchos documentos | enumera 2^n; el selector se rinde con mas de 10 | 80 documentos en 52 ms de CPU, exacto en enteros | `cierre_exacto.py` |
| Cache compartida entre dos modelos | B contesta lo de A | exige nombre; B contesta lo suyo | `prueba_chat.py` (parche en memoria) |
| Puerta de riesgo, umbral 1,5, cortes calibrados con las 400 filas | 1292 aciertos, 10 perdidas, 45,3 % ahorro | 1397, 8, 46,3 %. Siempre corto calibrado: 1456, 34 perdidas, 61,5 % | `riesgo_con_rival_calibrado.py` |
| Puerta de cache que cuenta lo pagado (minimo 1024, 90 %), coste frente a no recortar | 10 preguntas: 1,087; 30: 1,267 | 0,890 y 0,775 | `cache_por_repeticion.py` |

La ultima fila es una **simulacion**: proyecta los tokens medidos a grupos mas grandes que los reales. Con 2 o 3 preguntas la puerta nueva es algo peor (0,633 contra 0,609; 0,791 contra 0,739).
El cierre corregido se ha probado contra todos los subconjuntos hasta 10 documentos, y contra la enumeracion original en un caso de 15; mas alla solo se ha medido el tiempo. No se ha medido que ahorre tokens en preguntas reales.

## Para la IAG (PHI CORE)
**Ayuda**
- `cierre_exacto.py`: elegir que piezas guardar cuando valen por parejas y cada una cuesta. Da de una vez la solucion para todos los precios. Serviria para decidir que leyes o recuerdos conservar; no esta probado ahi.
- La regla de la cache: rehacer barato cada vez o pagar una vez y reutilizar, segun lo ya gastado.
- Aviso de metodo: medir ganancias y perdidas, y calibrar al rival antes de "protegerlo".
- Un corte aprendido en un dominio no vale en otro: en Hotpot conserva el 83,9 %, no el 99,5 %.

**No ayuda:** el selector de documentos (depende de ingles y titulos), el DP de orden y el chat. Nada de esto aprende leyes ni planifica.

## Sin mirar o sin poder comprobar
- `wiki.parquet` y `hp4.parquet` no aparecen en los sitios buscados: no he vuelto a ejecutar los selectores ni contado tokens desde el texto. Compruebo sumas y estadistica, no la extraccion de cada fila.
- No he ejecutado la generacion (8 preguntas; no permite concluir nada) ni ningun modelo.
- Del panel HTML solo he buscado direcciones y llamadas de red: no hay.
- LXIII, LXII, LXI y LX anidados: no auditados. Busqueda simple de claves y correos en LXIV y en 5 archivos de LXIII: nada.

## Repetir
Extraer LXIV y dar las rutas: `recalcula_tablas.py` (desde la carpeta LXIV), `riesgo_con_rival_calibrado.py sentiment_individual.csv`, `cache_por_repeticion.py cache64.csv`, `prueba_cierre.py LXIV auditoria/21`, `prueba_chat.py LXIV`. Salidas en `salida_*.txt`.
