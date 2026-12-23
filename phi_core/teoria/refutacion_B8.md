# Refutación B8: notas 60 a 64

Pruebas repasadas a mano; programa propio `refuta_B8_todo.py`. Una búsqueda genérica por nota, menos en 62: "variante" es juicio mío, no una revisión bibliográfica. Ningún enchufe se ha probado en PHI CORE.

| nota | veredicto | novedad | utilidad |
|---|---|---|---|
| 60 | corregido | variante | probar |
| 61 | corregido (alcance; T4 aguanta) | variante | probar |
| 62 | corregido | variante | no aporta |
| 63 | corregido | variante | probar (las catas) |
| 64 | corregido (alcance) | variante | probar, solo el "no" |

## 60. Mirar, pensar o guardar
**Aguanta el teorema 1 y sus corolarios.** Repetido: 4.000 y 300 casos, 0 fallos.
- **El punto 5 del enunciado corto es falso tal como está escrito.** Olvida "contando solo lo gastado en leyes falsas", que sí está en la nota. Contraejemplo (`60a`): G=1 con 0,9 y 3 con 0,1; a=5, c=1; la ley cierta necesita 3 datos. La regla da k*=1 y dice que no depende de cuántas leyes haya. Teniendo 3 datos, lo óptimo es conservar los 3 en las 6 últimas leyes falsas y bajar a 1 solo antes.
- **Faltaba un rival sencillo**: no comprar nunca y guardar solo si a·S ≥ c, sin h ni β (`60b`, 1.500 búsquedas nuevas). El índice solo gana por más de dos errores típicos en 1 de 12 combinaciones: a=0,3, c=0,05 (10,9 contra 14,6; diferencia 3,7 ± 1,6). Con a=0,3 o 3 y c=0,3 apunta a favor sin ser concluyente (1,9 ± 1,0 y 2,1 ± 1,3). Con a≥30 casi empatan, y en dos casos pierde por menos de 0,1. Además al índice se le dio h.
- Conclusión: sirve si observar es barato. Con observaciones caras basta la regla sencilla.

## 61. Ley de la duda
**T1 a T5 aguantan.** T4 con otro programa: 40 casos de 2 y 3 monedas, 0 fuera; P/d de 1,29 a 1,94.
- La cota de abajo es casi la definición de d más H3. La de arriba es la cota universal de la evidencia engañosa (Ville) sumada sobre rivales. Es un corolario corto y útil.
- H3 falla si el catálogo repite la misma función con dos fórmulas: d queda alta y el salto no llega. Hay que juntar las equivalentes antes de calcular d.
- **La memoria de longitudes, con la mezcla cambiada a mitad de vida** (`61b`, una serie de 60 mundos por sentido, ley cierta con 50 datos):

| | antes del cambio, plano / memoria | 10 mundos tras el cambio | 20 siguientes |
|---|---|---|---|
| cortas → largas | 1,00 / 1,00 | 0,50 / 0,30 | 0,30 / 0,55 |
| largas → cortas | 0,45 / 0,75 | 0,90 / 0,50 | 0,70 / 0,65 |

  Ayuda si la mezcla es estable; justo tras el cambio perjudica. Con duda < 0,05 la memoria se equivocó en 3 de 11 casos en los últimos 20 mundos; el plano, en 0 de 6. Pocas muestras, pero toca al aviso de seguridad. Haría falta mezclar memoria y plano, u olvidar.
- No pude repetir su tabla `aprende`: pasa de 40 s con la carga actual, también con 36 mundos.

## 62. Guardián
- **T1 y T4 necesitan al menos un prohibido.** Con d=0 hay un solo guardián maximal, no 2^m (`62a`: n=2 y 3).
- **La prueba de que T3b se alcanza está mal escrita.** Añadir x₀→1, x₀→2, … no sirve: tras x₀→1 ya se alcanza todo. Da 4, 7, 11, 16 pasos para m=3 a 6, no 6, 10, 15, 21. En orden inverso (x₀→m primero) sí se alcanza la cota, comprobado hasta m=8. El resultado se salva.
- T5 solo vale para guardianes que prueban la pieza como caja negra. Uno que lea el código y lo demuestre no mira estados uno a uno. T4 es contar bits; T2 es convexidad.
- **Rival que faltaba: vigilar al ejecutar** (`62b`). Se acepta toda pieza; antes de cada paso se mira solo el estado de llegada y, si no está autorizado, no se da. En su misma simulación: 0 prohibidos, 0 salidas y 9,9 preguntas de media (máximo 11). El guardián de T4 usa 11 y rechaza el 41 % de las piezas. Con una lista de estados permitidos, revisar cada pieza en todos los estados sobra, siempre que un paso se pueda parar.
- Su "mira solo el paso siguiente" era un rival flojo: miraba al admitir la pieza, no al usarla.
- Tablas repetidas, iguales. No acerca a aprender más, y la garantía no es real mientras todo viva en el mismo Python.

## 63. Frontera vista desde dentro
**T1, T2, T3, T5, T6 y T7 aguantan.** Repetido: T6, 20.964 parejas y 0 violaciones; T7b, exhaustivo e igual (2.880 casos). El ejemplo de la novena ley sale con código propio: 8 de 8 y 7 de 9.
- **T4 en el enunciado corto es falso sin una condición**: "aprender multiplica A por Q^k como mucho" pide que la máquina ya hablara en todas sus hojas. Con N=3, Q=2, una máquina que con una pregunta solo habla si ve un 1 tiene |A|=1; con otra más, hablando siempre, llega a 4, no a 2. La nota lo dice; el resumen no. La igualdad de fracciones pide que también sea consistente después.
- T3 y T4 son contar hojas; T2 y T6 son indistinguibilidad en una línea. Correctos y poco profundos.
- Las catas son lo útil, pero fueron 10 observaciones **de más**. Falta la comparación con el mismo total. No pude repetir `63_fe.py` (más de 40 s por orden).
- Leído en `nucleo.py`: `_prueba` no descarta preguntas ya respondidas, así que la causa propuesta es posible. Sigue sin aislarse.

## 64. Masa crítica
**T1 a T6 aguantan.** Rehechas las constantes de T3 y T4 (1,7 y 0,094 salen). Repetidos `certifica`, `cuarto`, `listo` y el final de `estructura`, iguales.
- **La forma cerrada de T4 está vacía en los tamaños medidos** (`64`): cubre s ≤ 0 con δ=1/16, 1/32 y 1/64, y s ≤ 1 con δ=1/128. Empieza a decir algo hacia δ=1/512 (s ≤ 5). El suelo de 7 sale de otra cota, calculada.
- Con δ entre 1/16 y 1/128, elegir viendo la familia necesita 9–25 piezas frente a un suelo de 1–7. Lo que cuesta de verdad sigue abierto.
- El umbral es el conocido de la percolación de arranque en grafos al azar, con la misma fórmula, (1−1/r)((r−1)!/·)^{1/(r−1)}. Hay versiones publicadas en hipergrafos.
- El certificado descarta el azar uniforme, que ninguna familia interesante sigue. No distingue entre estructuras.
- Regla del cuarto: "se enciende" no es fiable con estructura (99 síes, 1 acierto), que es el caso real. Entre 0,15 y 0,25 el "se apaga" falla el 11 %. Parar solo por debajo de 0,15 (falla el 1,2 %) sería más prudente, con un umbral elegido mirando estos datos.

## Lo que dejaría para probar
1. Diez catas al azar tras "fiable", con el **mismo** total de observaciones (63).
2. La duda d entre dos llamadas a `piensa`, juntando leyes equivalentes, y precio mitad memoria, mitad plano (61).
3. Guardar datos por a·S ≥ c, y el índice solo si observar es barato (60).
