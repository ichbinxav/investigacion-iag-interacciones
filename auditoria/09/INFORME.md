# Auditoría 09: matemáticas de PHI, refutaciones e informe

## Veredicto

Las cifras de `phi/INFORME.md` salen casi todas de sus datos, y las 158 huellas de PHI_RECOVERY cuadran. El problema no son las cuentas: son **dos ventajas medidas contra un rival flojo**, un consejo sin medir y un inventario que se ha quedado viejo.

## Fallos

**Medios**

1. **«435 frente a 500: un 13 %» sigue siendo demasiado.** El rival hace siempre 5 preguntas, y el árbol de PHI para antes. Si el plan fijo también para cuando queda una sola ley, gasta 4,52 de media frente a 4,36: la ventaja es del **3,6 %** (5,0 % con las mismas cinco preguntas del informe en su mejor orden). La cifra está copiada en `INVENTARIO_MATEMATICAS.md:84` e `IAG_TODO_LO_UTIL.md:86`.
2. **«La memoria deja de compensar por debajo del 20–25 %» vale para el programa Q22, no para la memoria.** Si las preguntas de comprobación se aprovechan para reaprender, con un 20 % de repetición gasta 0,86 veces lo que cuesta no tener memoria, y sin repetición empata (1,00). `phi/refutar_1/salidas/r3_q22.txt` ya lo había medido y el informe lo omitió. Copiado en `IAG_TODO_LO_UTIL.md:128`.
3. **PHI_RECOVERY está atrasado.** Da 13 bloques por no comprobables, pero todos tienen ya reconstrucción posterior en `phi_core/bloques13`. Casi ninguna da la cifra original, así que siguen sin confirmarse.
4. **Parte de la revisión ya no se podía repetir.** Ocho programas (4 de `refutar_1`, 4 de `iag_q`) llevan escrita una carpeta temporal borrada.
5. **`phi/monta_recovery.py:4` borra PHI_RECOVERY entera** antes de rehacerla. Si alguien añade ahí el chat completo, se pierde al volver a ejecutarlo. Solo leído.

**Leves**

- «Sus cuentas están bien: 26 cifras»: son 25. La de PHI‑77 es 2,898 y pone 2,89 (`phi/comprobacion_final/salida_historia.txt`).
- Las 8 falsas alarmas de PHI‑152 son con poco ruido. Con 100 veces más ruido son 21, y no se dice.
- Las macros «ahorran un 46–67 % en su familia» solo en objetivos fabricados con esas macros (`refutar_2/r1_salida.txt`). En `bloques13/RESUMEN_A.md` tampoco ganan en su propia familia (+7 % y +33 %).

## Mejoras medidas

| Qué | Antes | Después | Archivo |
|---|---|---|---|
| Elegir la ley sin términos de más (EBIC, método conocido), 200 mundos nuevos con 20 pasos amplios | 186 de 200 | **193 de 200**; 7 ganados y 0 perdidos, p = 0,016 | `ley_con_menos_terminos_de_mas.py` |
| Lo mismo sin pasos amplios | 159 (poco ruido) y 50 (mucho) | 171 y 54; ninguno perdido | igual |
| Detectar una ley equivocada con ruido del 5 %: 10 preguntas nuevas, dentro o fuera del rango visto | dentro: 0–4 % (ruido conocido) | **fuera: 89–96 %** (leyes de la lista confundidas) | `salir_del_rango.py` |
| Repetir programas con la carpeta borrada | Q14, Q04 y Q25 fallan | Los tres dan lo guardado (en Q04 cambian solo los tiempos) | `corre_portatil.py` |
| Índice de PHI: iteraciones «no comprobables» que citan la reconstrucción posterior | 0 de 37 | 37 de 37, y si sale la cifra | `INDICE_PHI_al_dia.csv` |

**Sobre salir del rango:**

- Con leyes ajenas a la lista, fuera del rango se detectan x·cos(2x) (99,8 %), sen(1,3x) (96 %) y |x| (100 %).
- **tanh(2x) se escapa: 3,2 %**, igual que una falsa alarma. Salir del rango es necesario, pero no garantiza nada.
- La falsa alarma con la ley buena es del 2,6–2,7 % con el ruido conocido, no el 1 % previsto. Con el ruido estimado baja al 0,8–0,9 %.

**Sobre EBIC:** los 193 aciertos salen en los mismos mundos con los dos ruidos. No son dos confirmaciones independientes.

## Lo que está bien

- **812 a 579, ahorro cero:** confirmado. Gauss probando los seis órdenes de columnas basta. En 4 bits ya no: con 24 órdenes queda un 4,05 % por encima del óptimo, y un 1,96 % usando también la traspuesta y la inversa.
- PHI‑150 y 153, Q13 (10,3 %), Q14 (95 %), 3,74 % y el recuento de 44 bloques.

## Para la IAG (PHI CORE)

**Ayuda:** comprobar fuera del rango ya visto; penalizar por cuántas leyes se han probado; reutilizar las preguntas de comprobación para reaprender; dejar que los rivales también paren antes.

**No ayuda:** las 5 preguntas nuevas dentro del rango cuando hay ruido, y citar el 13 % o el 20–25 %. Nada de esto es un avance hacia una IAG: son mejoras de método en problemas pequeños e inventados.

## Texto que propongo para el informe

- Donde dice «435 frente a 500: un 13 %»: «3,6 % frente a un plan fijo que también para a tiempo».
- Donde dice «Deja de compensar por debajo del 20–25 %»: «Ese programa deja de compensar ahí; aprovechando las comprobaciones, la memoria no sale más cara ni sin repetición».

## Qué he hecho y qué no

- **Ejecutado:** todo lo de las tablas, más Q08 y Q30 de `refutar_1`. En `coherencia.py`, los puntos 1 y 2 de los fallos están anotados a mano; su medida está en `salida_gauss_y_orden_fijo.txt` y `salida_memoria_rival.txt`.
- `gauss_y_orden_fijo.py` y `memoria_rival.py` ya estaban en esta carpeta cuando empecé. Los he leído y ejecutado de nuevo; el segundo sale idéntico.
- **Solo leído:** las salidas de `matematicas`, `refutar_2` y `bloques13`. No he repetido esos programas.
- **No mirado:** las demostraciones línea a línea, los programas de `memoria_economia` y casi todos los de `dinamica` y `busqueda_circuitos`, la búsqueda de antecedentes y patentes, los ZIP y DOCX por dentro, y `phi_core/universos` (prohibido).
- Las demás rutas rotas (Q13, Q22, `r6`, `r7` y los cuatro de `iag_q`) no las he probado con el lanzador. `r7` y `a0` necesitan además resultados que ya no existen.
