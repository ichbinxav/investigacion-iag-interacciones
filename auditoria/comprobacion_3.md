# Comprobación 3: auditorías 13 a 18

23-12-2026. He intentado tumbar cada fallo grave o medio y cada mejora. No he modificado nada; esto es lo único que escribo.
«Ejecutado» = lo he repetido yo. «Leído» = solo he contrastado el texto con su fuente.

## Lo que cambia
1. **Cae una mejora de la 14 (H140).** Presenta 250 intervenciones y 3.851 lecturas calculando el segundo estímulo sobre la marcha, y deja «sin resolver» si existe un par fijo. **Ya existía**: está en `agentes/cz_refutar/t2.py` (P2) y en `agentes/cz_h130_h140/INFORME.md`. Ejecutado en sus mismas redes: el par fijo separa las 2.632 reglas e identifica 120 de 120 redes con **240 intervenciones y 3.840 lecturas**, y 60 de 60 en su segundo lote (120 frente a sus 126 intervenciones). Es más barato, sin búsqueda y siempre basta con dos.
2. **La copia «corregida» de la 15 conserva un error.** `15/IAG_TODO_LO_UTIL_corregido.md`, línea 50, sigue diciendo que H120 «ahorra un 7,2 % sin memoria», la cifra que la 13 obliga a retirar. Su control de «0 de 20 defectos» no lo ve porque solo busca los 20 que ya conocía.
3. **La memoria de piezas de la 14 es real, pero tiene un coste que no cuenta.** Con presupuesto 200 también baja en adquisición (99,0 a 93,3 %) y en retención (99,6 a 94,0 %), no solo en lo nuevo (61,8 a 46,4 %). Sumando las 64 tareas por mundo pasa de un 59,5 % a un 73 %: +13 puntos, no +19,8.
4. **Cuatro graves los dejo en medios:** los dos de la 15, y los dos de la 16. Son ciertos, pero son documentos desfasados o una conclusión mal extendida, no resultados falsos del sistema.

## 13. Cognition Zero H108 a H120
| Punto | Resultado |
|---|---|
| Rival con signo de H120 | **Confirmado, grave.** Ejecutado con programa propio: 28.602.197 el rival, 29.339.551 el aprendido (cifra que la 13 solo había leído), 72,4 % de claves exactas, 24 de 41 siempre. Matiz: el informe anterior ya avisaba de que preparar el orden no se cobraba a ninguno de los dos; H120 consulta tablas y el rival evalúa los predictores, así que no es lo mismo |
| H115 entrega modelos falsos | **Confirmado, grave.** Repetidas 20 de sus semillas (3 entregados, 3 falsos). En 54 semillas mías (977300000-53): 14 entregados, 14 falsos. `composition.py` líneas 52 y 59 leen solo la celda 0 |
| H110 no olvida | **Confirmado, medio.** Sus datos dan 703,6; en 3 semillas mías, 705,3 frente a 297 |
| H116, 50,4 % depende de una familia | **Confirmado, medio.** Mismas cifras. Sin «wide» queda en el 46,2 %. El criterio se fijó sobre el total, y el total sí lo cumplía |
| «Evaluaciones» no equivale a trabajo | **Confirmado, medio** |
| Mejora H115 | **Aguanta.** 54 de 54 certificados en mis semillas, frente a 0. Preguntas: unas 1.310 frente a 2.020. Con controladores, 18 de 18 y 1.709 frente a 2.332. Sin controladores gasta un 73 % más |
| Mejora H110 | **Aguanta.** Tabla recalculada desde sus datos. En 3 semillas mías por familia: cambio 463 frente a 623; cada 10 tareas 633 frente a 1.211; dos grupos 462 frente a 570. Peor en estable (346 frente a 326) y con excepción (378 frente a 349) |
| Tope de 28 preguntas | **Aguanta** para la fase de lectura por grupos. Ejecutado |

## 14. H130, H140 y COGNITION_01
- **Coste mal escrito en el teorema: confirmado, medio.** Con f = 2 salen 12 y 11, no 10 y 9. La copia de `H140.zip` tiene el mismo error (línea 119).
- **LEEME de E8: confirmado, medio.** Leído en los JSON: `hold` pasa de 140,08 a 141,09.
- **Memoria de piezas: aguanta con el matiz del punto 3.** Repetida con salida idéntica byte a byte: +19,79. En 12 semillas mías por dominio (97700-97711): +16,44 [11,86; 21,12]; lo nuevo baja 17 puntos. No he repetido 100, 500 ni 2.000.
- **Redondeo para todo r hasta 5 canales: aguanta.** 7.020 familias, ejecutado.
- **Nota corregida: aguanta.** El número nuevo es correcto.
- **Menos intervenciones en H140: descartada** (punto 1). Sus cuentas salen; lo que falla es la comparación.
- Muestra de leves: H130 (p = 0,078) y la huella de PROCEDENCIA.md, ciertos.

## 15. IAG_TODO_LO_UTIL e INVENTARIO
- **Originales «perdidos»: confirmado, medio.** Las seis versiones tienen archivos con huella correcta. No siempre completas: XV 38 presentes y 10 sin copia, XLIV 140 y 51, LVIII 29 y 9, LIX 108 y 30.
- **H90, 16 pruebas: confirmado, medio.** Ejecutado: con cuatro acciones defectuosas, 0 de 100; con una, 226 de 1.000. La cifra era cierta; lo falso es generalizarla.
- **445 de 450: confirmado, medio.** 445 resueltos, 5 abstenciones, 0 falsos; antes 438.
- **BM25, 83 % frente a 79,6 %, marca (R), WL28, Q22 y desfase: confirmados, medios.** Leídos en sus fuentes. En WL28, el 0,8 % es del modelo servido.
- **H140 en las mismas redes: aguanta.** Repetidas las 200: 179,3 frente a 235,7.
- **Reparar con 7 preguntas, originales localizados y prueba de 26−2√57: aguantan.** Las 7 preguntas solo valen sin ruido y con un cambio como mucho; con tres cambios repara mal en silencio.
- **Copias corregidas: aguantan a medias** (punto 2).

## 16. MATRIZ_INTERACCIONES
- **Cobertura desfasada: confirmado, medio.** 45 versiones; X a XX, XXIII, XXIV, XXXIV a XLII y XLIV no tienen ninguna fila. El ZIP es posterior a la matriz.
- **CIFAR-10H: confirmado, medio.** `front.csv` da 157,0 con 5 rondas, 202,0 con 12,2, 234,2 con 22,2, y un solo 203 (media de su grupo, 191,8). La regla está en `frente.py`. No he podido ejecutarla con los votos: no encontré el archivo con ese formato.
- **El JSON contradice al texto: confirmado, medio.** 3 entradas de cruce y 3 filas con fórmulas rotas.
- **Fila 130 (IX): confirmado, medio.** Con programa propio, la fórmula del texto da 201.163 consultas (34,6 %) y 98,955 % en 194.638. `auditoria.py` usa `m-v`.
- **Filas reproducidas: aguanta en 19 de las 21 nuevas.** Las otras dos (261 y 262) solo contra la tabla archivada. H121 (fila 514) no lo he repetido.
- **Coherencia de la copia: aguanta.** 0 diferencias. Mide coherencia, no verdad.

## 17. Interacciones XXXIV a XLIV
- **XXXVII, 12,3 %: confirmado, grave.** 175.677 frente a 175.498. Contra la mejor regla fija (`context`, 188.087) el ahorro es del 6,6 %.
- **XXXV: confirmado, medio.** Ejecutadas las 7 fuentes: 19.773 frente a 21.338, un 7,3 %; sin bike, 1,8 %.
- **XLII: confirmado, medio.** 2/128 × 15 = 0,234.
- **XXXIX y XL: confirmado, medio.** 2,26 %, 1,15 % y 0,08 %.
- **Cotas de XLIV: aguantan.** Ejecutados los tres modos del verificador (constantes 0,4208, 1,0933 y 1,0456) y revisado el razonamiento de la inferior: no encuentro fallo. Para más de 2 fallos la superior vale porque el descuento no disminuye al crecer d.
- **Constantes de 5 y 6 posiciones: aguantan** en coma flotante: 0,4867725 y 0,5333333. Para 6 partí del estado guardado por el auditor.

## 18. Interacciones, parte 01
- **Bosque de IV: confirmado, medio.** 346,4 con 36 píxeles fijos y 345,6 con 64, cinco semillas cada uno.
- **Dígitos de II: confirmado, medio.** Mismas cifras en las 8 redes.
- **LXVII, piloto y política B: confirmados, medios.** Las otras reducciones también hacen 3/3. B tiene 3.154 evidencias con 60,22 %, frente a 3.193 de la regla base.
- **Rango exacto del límite de II: aguanta.** Un programa lineal mío para t = 3 a 12 alcanza c con m₀ piezas y se queda por debajo con una menos.
- **Redondeo de cada peso: aguanta.** 0,546 a 0,139 y 10.768 bytes. Técnica conocida; no cambia el acierto.
- **Estabilidad de III: aguanta.** Repetidas 3 de las 15 réplicas, iguales; el resto, leído en su JSON.
- **Regla de lectura de IV: cierta e inútil,** como dice el propio auditor (36,16 a 36,05).

## Huecos
- No repetido: presupuestos 100, 500 y 2.000 de la memoria de piezas; los 100 + 160 mundos completos de H115 (solo muestra y recuento de sus datos); checker.py de H121; la regla de CIFAR-10H con los votos; 12 réplicas de III.
- Leves: solo muestra (H130, huellas, fila 394, fórmulas rotas, Gauss 579/585). No he mirado los de olor.
- Q22, BM25, WL28 y E8: contrastados con sus informes o JSON, sin recalcular.
- La demostración de estabilización de XLIV y la de necesidad de II no las he revisado paso a paso; de la segunda tengo la comprobación numérica.
- Mis pruebas en semillas nuevas son pequeñas: confirman la dirección, no afinan las cifras.
